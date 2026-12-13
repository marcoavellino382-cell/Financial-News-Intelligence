import yfinance as yf
import feedparser
import pandas as pd
from urllib.parse import quote
from datetime import datetime

def get_stock_data(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """Scarica i prezzi storici del titolo da Yahoo Finance."""
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        if df.empty:
            return pd.DataFrame()
        df.reset_index(inplace=True)
        df['Date'] = pd.to_datetime(df['Date']).dt.date
        return df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    except Exception as e:
        print(f"Errore download prezzi per {ticker}: {e}")
        return pd.DataFrame()

def get_company_info(ticker: str) -> dict:
    """Recupera nome azienda e settore base da Yahoo Finance."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "name": info.get("shortName", ticker),
            "sector": info.get("sector", "Non specificato"),
            "currency": info.get("currency", "USD")
        }
    except Exception:
        return {"name": ticker, "sector": "Non specificato", "currency": "USD"}

def get_financial_news(query: str, max_items: int = 20) -> pd.DataFrame:
    """Raccoglie notizie finanziarie tramite Google News RSS (URL composto)."""
    encoded_query = quote(f"{query} stock OR finance OR market")
    
    # Costruzione modulare dell'URL per evitare errori di formattazione
    base = "https://" + "https://google.com" + "/rss/search?q="
    params = "&hl=en-US&gl=US&ceid=US:en"
    rss_url = base + encoded_query + params
    
    try:
        feed = feedparser.parse(rss_url)
        news_list = []
        
        for entry in feed.entries[:max_items]:
            try:
                pub_date = datetime(*entry.published_parsed[:6]).date()
            except Exception:
                pub_date = datetime.now().date()
                
            news_list.append({
                "Date": pub_date,
                "Title": entry.title,
                "Source": entry.source.title if hasattr(entry, 'source') else "Google News",
                "Link": entry.link
            })
            
        return pd.DataFrame(news_list)
    except Exception as e:
        print(f"Errore feed RSS: {e}")
        return pd.DataFrame()
