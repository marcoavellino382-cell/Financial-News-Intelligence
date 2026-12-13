import yfinance as yf
import feedparser
import pandas as pd
import urllib.request
from urllib.parse import quote
from datetime import datetime, timedelta

def get_stock_data(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """Scarica i prezzi storici con Yahoo Finance e fallback automatico su Stooq."""
    # 1. Tentativo primario con yfinance
    try:
        df = yf.download(ticker, period=period, progress=False, auto_adjust=True)
        if not df.empty:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df.reset_index(inplace=True)
            df['Date'] = pd.to_datetime(df['Date']).dt.date
            return df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    except Exception as e:
        print(f"yfinance fallback attivato per {ticker}: {e}")

    # 2. Fallback su Stooq (non blocca gli IP cloud)
    try:
        days_map = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365}
        days = days_map.get(period, 30)
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
        end_date = datetime.now().strftime("%Y%m%d")
        
        stooq_ticker = f"{ticker.lower()}.us" if "." not in ticker else ticker.lower()
        url = f"https://stooq.com{stooq_ticker}&d1={start_date}&d2={end_date}&i=d"
        df = pd.read_csv(url)
        
        if not df.empty and 'Close' in df.columns:
            df['Date'] = pd.to_datetime(df['Date']).dt.date
            df.sort_values('Date', inplace=True)
            return df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    except Exception as e:
        print(f"Errore anche su Stooq per {ticker}: {e}")

    return pd.DataFrame()

def get_company_info(ticker: str) -> dict:
    """Recupera nome azienda e settore base."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.fast_info
        return {
            "name": ticker,
            "sector": "Mercati Azionari",
            "currency": getattr(info, "currency", "USD")
        }
    except Exception:
        return {"name": ticker, "sector": "Mercati Azionari", "currency": "USD"}

def get_financial_news(query: str, max_items: int = 20) -> pd.DataFrame:
    """Raccoglie notizie finanziarie tramite Google News RSS."""
    encoded_query = quote(f"{query} stock OR finance OR market")
    domain = "https://google.com"
    rss_url = f"https://{domain}/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
    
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
