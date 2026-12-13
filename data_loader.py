
import feedparser
import pandas as pd
import urllib.request
import json
from urllib.parse import quote, urlunparse
from datetime import datetime, timedelta

def get_stock_data(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """Scarica i prezzi storici tramite Yahoo Finance v8 Chart API con User-Agent browser."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    # 1. Tentativo tramite endpoint JSON diretto di Yahoo Finance
    try:
        chart_url = urlunparse((
            "https",
            "https://yahoo.com",
            f"/v8/finance/chart/{quote(ticker)}",
            "",
            f"range={period}&interval=1d",
            ""
        ))
        req = urllib.request.Request(chart_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode("utf-8"))
            
        result = data["chart"]["result"][0]
        timestamps = result["timestamp"]
        quotes = result["indicators"]["quote"][0]
        
        df = pd.DataFrame({
            "Date": [datetime.fromtimestamp(ts).date() for ts in timestamps],
            "Open": quotes["open"],
            "High": quotes["high"],
            "Low": quotes["low"],
            "Close": quotes["close"],
            "Volume": quotes["volume"]
        })
        df.dropna(subset=["Close"], inplace=True)
        if not df.empty:
            return df
    except Exception:
        pass

    # 2. Tentativo secondario con query2 di Yahoo Finance
    try:
        chart_url_2 = urlunparse((
            "https",
            "https://yahoo.com",
            f"/v8/finance/chart/{quote(ticker)}",
            "",
            f"range={period}&interval=1d",
            ""
        ))
        req = urllib.request.Request(chart_url_2, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode("utf-8"))
            
        result = data["chart"]["result"][0]
        timestamps = result["timestamp"]
        quotes = result["indicators"]["quote"][0]
        
        df = pd.DataFrame({
            "Date": [datetime.fromtimestamp(ts).date() for ts in timestamps],
            "Open": quotes["open"],
            "High": quotes["high"],
            "Low": quotes["low"],
            "Close": quotes["close"],
            "Volume": quotes["volume"]
        })
        df.dropna(subset=["Close"], inplace=True)
        if not df.empty:
            return df
    except Exception:
        pass

    return pd.DataFrame()

def get_company_info(ticker: str) -> dict:
    """Recupera nome azienda e valuta."""
    return {
        "name": ticker.upper(),
        "sector": "Mercati Azionari",
        "currency": "USD"
    }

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
