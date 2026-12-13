# 📈 Financial News Intelligence

Una piattaforma interattiva di **Financial News Intelligence** basata su **NLP (Natural Language Processing)** e modelli **Transformer**, progettata per raccogliere notizie finanziarie in tempo reale, analizzare il sentiment di mercato, rilevare eventi societari critici e correlarli con l'andamento storico dei titoli azionari.

---

## 🎯 Funzionalità Principali

* **Raccolta Dati Automatizzata (`data_loader.py`):**
  * Estrazione delle serie storiche dei prezzi azionari tramite endpoint JSON di Yahoo Finance.
  * Aggregazione in tempo reale di notizie finanziarie mirate per ticker tramite feed RSS di Google News.
* **Motore NLP Finanziario (`nlp_engine.py`):**
  * **Sentiment Analysis:** Utilizzo di un modello Transformer fine-tuned sul dominio finanziario (`DistilRoBERTa-financial-sentiment`) per classificare ogni notizia (*Positive*, *Negative*, *Neutral*) con relativo punteggio di confidenza.
  * **Event Detection:** Individuazione automatica di eventi chiave (Trimestrali & Utili, M&A/Acquisizioni, Cambio Management, Regolamentazione & Legale, Prodotto & Partnership, Macroeconomia).
  * **Sector Classification:** Categorizzazione semantica delle notizie per settore di riferimento (*Technology*, *Financials*, *Energy*, *Healthcare*, *Consumer*).
* **Dashboard Interattiva (`app.py`):**
  * **KPI Cards:** Monitoraggio immediato del prezzo attuale, variazione percentuale, sentiment medio NLP ed eventi dominanti.
  * **Analisi Visiva Prezzo vs Sentiment:** Grafico interattivo a doppio asse (Plotly) che sovrappone l'andamento del prezzo di chiusura alle barre giornaliere del sentiment score.
  * **Esplorazione Notizie:** Tabella dinamica filtrabile per sentiment e tipologia di evento, con barra di confidenza del modello e link diretto alla fonte.

---

## 🛠️ Stack Tecnologico

* **Linguaggio:** Python 3
* **NLP & Deep Learning:** Hugging Face `transformers`, PyTorch (CPU)
* **Data Processing & Ingestion:** `pandas`, `feedparser`, `urllib`
* **Frontend & Data Visualization:** `streamlit`, `plotly`

---

## 📂 Struttura del Progetto

```text
financial-news-intelligence/
├── app.py              # Interfaccia web Streamlit, KPI e grafici Plotly
├── data_loader.py      # Ingestion prezzi storici e feed RSS notizie finanziarie
├── nlp_engine.py       # Pipeline Transformer per sentiment e classificazione eventi
├── requirements.txt    # Dipendenze Python ottimizzate per deploy cloud
└── README.md           # Documentazione del progetto
```

---

## ☁️ Deploy

L'applicazione è ottimizzata per il deploy gratuito su **Streamlit Community Cloud** grazie all'uso di PyTorch su CPU e al caching in memoria dei modelli Transformer (`@st.cache_resource`).
