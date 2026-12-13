import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data_loader import get_stock_data, get_company_info, get_financial_news
from nlp_engine import analyze_news_dataframe

# Configurazione pagina
st.set_page_config(
    page_title="Financial News Intelligence",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Financial News Intelligence")
st.markdown("Analisi NLP del sentiment finanziario, rilevamento eventi e correlazione con l'andamento dei titoli.")

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Parametri di Ricerca")
    ticker = st.text_input("Ticker del Titolo (es. AAPL, NVDA, ENI.MI)", value="NVDA").upper().strip()
    period = st.selectbox("Orizzonte Temporale Prezzi", options=["1mo", "3mo", "6mo", "1y"], index=0)
    max_news = st.slider("Numero massimo di notizie da analizzare", min_value=5, max_value=30, value=15)
    
    run_btn = st.button("🚀 Avvia Analisi", type="primary", use_container_width=True)

# --- ESECUZIONE ---
if run_btn or "analyzed_data" not in st.session_state:
    with st.spinner(f"Raccolta dati e analisi NLP per {ticker}..."):
        info = get_company_info(ticker)
        df_prices = get_stock_data(ticker, period=period)
        
        # Cerca news usando sia il nome azienda che il ticker
        search_term = info["name"] if info["name"] != ticker else ticker
        df_news_raw = get_financial_news(search_term, max_items=max_news)
        df_news = analyze_news_dataframe(df_news_raw)
        
        st.session_state["analyzed_data"] = {
            "ticker": ticker,
            "info": info,
            "prices": df_prices,
            "news": df_news
        }

data = st.session_state["analyzed_data"]
info = data["info"]
df_prices = data["prices"]
df_news = data["news"]

if df_prices.empty:
    st.error(f"Impossibile trovare dati di mercato per il ticker **{data['ticker']}**. Verifica il simbolo su Yahoo Finance.")
    st.stop()

# Intestazione Azienda
st.subheader(f"{info['name']} ({data['ticker']}) — Settore: {info['sector']}")

# --- KPI CARDS ---
col1, col2, col3, col4 = st.columns(4)

last_price = df_prices["Close"].iloc[-1]
first_price = df_prices["Close"].iloc[0]
pct_change = ((last_price - first_price) / first_price) * 100

col1.metric("Prezzo Attuale", f"{last_price:.2f} {info['currency']}", f"{pct_change:+.2f}%")

if not df_news.empty:
    avg_sentiment = df_news["Sentiment_Score"].mean()
    sent_label = "Positivo 🟢" if avg_sentiment > 0.1 else ("Negativo 🔴" if avg_sentiment < -0.1 else "Neutrale ⚪")
    col2.metric("Sentiment Medio NLP", sent_label, f"Score: {avg_sentiment:+.2f}")
    
    key_events_count = len(df_news[df_news["Event_Type"] != "📰 News Generale"])
    col3.metric("Eventi Rilevanti Individuati", f"{key_events_count} / {len(df_news)}")
    
    top_event = df_news["Event_Type"].value_counts().index[0]
    col4.metric("Tema Dominante", top_event)
else:
    col2.metric("Sentiment Medio NLP", "N/D")
    col3.metric("Eventi Rilevanti", "0")
    col4.metric("Tema Dominante", "N/D")

st.divider()

# --- GRAFICO PREZZO VS SENTIMENT ---
st.subheader("📊 Collegamento tra Andamento Titolo e Sentiment Giornaliero")

fig = make_subplots(specs=[[{"secondary_y": True}]])

# Linea Prezzo
fig.add_trace(
    go.Scatter(
        x=df_prices["Date"], 
        y=df_prices["Close"], 
        name="Prezzo Chiusura",
        line=dict(color="#2962FF", width=2.5)
    ),
    secondary_y=False
)

# Barre Sentiment aggregato per data
if not df_news.empty:
    daily_sent = df_news.groupby("Date")["Sentiment_Score"].mean().reset_index()
    colors = ["#00C853" if val >= 0 else "#D50000" for val in daily_sent["Sentiment_Score"]]
    
    fig.add_trace(
        go.Bar(
            x=daily_sent["Date"],
            y=daily_sent["Sentiment_Score"],
            name="Sentiment Score Medio",
            marker_color=colors,
            opacity=0.6
        ),
        secondary_y=True
    )

fig.update_layout(
    height=420,
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=20, r=20, t=30, b=20)
)
fig.update_yaxes(title_text=f"Prezzo ({info['currency']})", secondary_y=False)
fig.update_yaxes(title_text="Sentiment Score (-1 a +1)", range=[-1.1, 1.1], secondary_y=True)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# --- TABELLA NOTIZIE E FILTRI ---
st.subheader("🗞️ Analisi Notizie, Settori ed Eventi")

if not df_news.empty:
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        sel_sentiment = st.multiselect(
            "Filtra per Sentiment", 
            options=df_news["Sentiment"].unique(), 
            default=df_news["Sentiment"].unique()
        )
    with f_col2:
        sel_event = st.multiselect(
            "Filtra per Tipologia Evento", 
            options=df_news["Event_Type"].unique(), 
            default=df_news["Event_Type"].unique()
        )

    filtered_df = df_news[
        (df_news["Sentiment"].isin(sel_sentiment)) & 
        (df_news["Event_Type"].isin(sel_event))
    ].copy()

    # Formattazione visiva del sentiment
    def format_sentiment(val):
        if val == "Positive":
            return "🟢 Positive"
        elif val == "Negative":
            return "🔴 Negative"
        return "⚪ Neutral"

    filtered_df["Sentiment"] = filtered_df["Sentiment"].apply(format_sentiment)

    st.dataframe(
        filtered_df[["Date", "Sentiment", "Confidence", "Event_Type", "News_Sector", "Title", "Source", "Link"]],
        column_config={
            "Link": st.column_config.LinkColumn("Articolo", display_text="Leggi 🔗"),
            "Confidence": st.column_config.ProgressColumn("Confidenza FinBERT", min_value=0, max_value=1, format="%.2f")
        },
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("Nessuna notizia recente trovata per questo titolo.")
