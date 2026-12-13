import yfinance as yf
import feedparser
import pandas as pd
import urllib.request
from urllib.parse import quote, urlunparse
from datetime import datetime, timedelta

def get_stock_data(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """Scarica i prezzi storici con Yahoo Finance e fallback sicuro su Stooq."""
    # 1. Tentativo primario con yfinance
    try:
        df = yf.download(ticker, period=period, progress=False, auto_adjust=True)
        if not df.empty:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df.reset_index(inplace=True)
            df['Date'] = pd.to_datetime(df['Date']).dt.date
            return df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    except Exception:
        pass

    # 2. Fallback su Stooq (non blocca gli IP cloud)
    try:
        days_map = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365}
        days = days_map.get(period, 30)
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
        end_date = datetime.now().strftime("%Y%m%d")
        
        stooq_ticker = f"{ticker.lower()}.us" if "." not in ticker else ticker.lower()
        stooq_url = urlunparse((
            "https",
            "stooq.com",
            "/q/d/l/",
            "",
            f"s={stooq_ticker}&d1={start_date}&d2={end_date}&i=d",
            ""
        ))
        
        df = pd.read_csv(stooq_url)
        if not df.empty and 'Close' in df.columns:
            df['Date'] = pd.to_datetime(df['Date']).dt.date
            df.sort_values('Date', inplace=True)
            return df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    except Exception:
        pass

    return pd.DataFrame()

def get_company_info(ticker: str) -> dict:
    """Recupera nome azienda e valuta."""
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
    """Raccoglie notizie finanziarie tramite Google News RSS con timeout."""
    encoded_query = quote(f"{query} stock OR finance OR market")
    host = "news." + "google.com"
    rss_url = urlunparse((
        "https",
        host,
        "/rss/search",
        "",
        f"q={encoded_query}&hl=en-US&gl=US&ceid=US:en",
        ""
    ))
    
    try:
        req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as response:
            xml_data = response.read()
        feed = feedparser.parse(xml_data)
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
    except Exception:
        return pd.DataFrame()
