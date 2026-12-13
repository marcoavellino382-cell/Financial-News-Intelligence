import streamlit as st
from transformers import pipeline
import pandas as pd

@st.cache_resource(show_spinner="Caricamento modello FinBERT in corso...")
def load_sentiment_model():
    """Carica FinBERT per l'analisi del sentiment finanziario."""
    return pipeline("sentiment-analysis", model="ProsusAI/finbert")

def classify_sector_and_event(title: str) -> tuple:
    """
    Classifica settore ed evento rilevante tramite regole semantiche veloci 
    (ottimizzato per evitare out-of-memory su Streamlit Cloud).
    """
    t = title.lower()
    
    # 1. Individuazione Eventi Rilevanti
    if any(k in t for k in ["earnings", "q1", "q2", "q3", "q4", "revenue", "profit", "guidance", "quarter", "trimestrale"]):
        event = "📊 Trimestrale & Utili"
    elif any(k in t for k in ["merger", "acquire", "acquisition", "buyout", "deal", "stake", "acquisizione"]):
        event = "🤝 M&A / Acquisizioni"
    elif any(k in t for k in ["ceo", "cfo", "board", "resign", "appoint", "executive", "management"]):
        event = "👔 Cambio Management"
    elif any(k in t for k in ["sec", "lawsuit", "fine", "antitrust", "regulation", "investigation", "ban", "fda"]):
        event = "⚖️ Regolamentazione & Legale"
    elif any(k in t for k in ["launch", "ai", "product", "partnership", "contract", "innovation", "chip"]):
        event = "🚀 Prodotto & Partnership"
    elif any(k in t for k in ["fed", "rates", "inflation", "tariff", "macro", "economy"]):
        event = "🌍 Macroeconomia"
    else:
        event = "📰 News Generale"

    # 2. Classificazione Settore della Notizia
    if any(k in t for k in ["ai", "software", "cloud", "semiconductor", "chip", "tech", "apple", "nvidia", "microsoft"]):
        sector = "Technology"
    elif any(k in t for k in ["bank", "fed", "interest rate", "credit", "investment", "fund", "wall street"]):
        sector = "Financials"
    elif any(k in t for k in ["oil", "gas", "renewable", "solar", "energy", "ev", "battery"]):
        sector = "Energy & Utilities"
    elif any(k in t for k in ["drug", "pharma", "fda", "biotech", "health", "clinical"]):
        sector = "Healthcare"
    elif any(k in t for k in ["retail", "consumer", "sales", "luxury", "automotive", "car"]):
        sector = "Consumer"
    else:
        sector = "Corporate / Altro"

    return sector, event

def analyze_news_dataframe(df_news: pd.DataFrame) -> pd.DataFrame:
    """Applica FinBERT e la classificazione eventi/settori al DataFrame delle news."""
    if df_news.empty:
        return df_news

    sentiment_pipe = load_sentiment_model()
    
    titles = df_news["Title"].tolist()
    results = sentiment_pipe(titles, truncation=True, max_length=512)
    
    sentiments = []
    scores = []
    numeric_scores = []
    sectors = []
    events = []
    
    for title, res in zip(titles, results):
        label = res['label'].capitalize() # Positive, Negative, Neutral
        conf = round(res['score'], 3)
        
        # Punteggio numerico (-1 a +1) per correlazione con il prezzo
        if label == "Positive":
            num_score = conf
        elif label == "Negative":
            num_score = -conf
        else:
            num_score = 0.0
            
        sec, evt = classify_sector_and_event(title)
        
        sentiments.append(label)
        scores.append(conf)
        numeric_scores.append(num_score)
        sectors.append(sec)
        events.append(evt)
        
    df_news["Sentiment"] = sentiments
    df_news["Confidence"] = scores
    df_news["Sentiment_Score"] = numeric_scores
    df_news["News_Sector"] = sectors
    df_news["Event_Type"] = events
    
    return df_news
