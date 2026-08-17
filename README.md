# 🛡️ VERITAS — AI-Powered Fake News Detector & Credibility Analysis Suite

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.2%2B-F7931E.svg)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**VERITAS** is a full-stack, AI-powered application designed to analyze, classify, and evaluate the credibility of news articles, online headlines, and media domains. By combining statistical Machine Learning, advanced sublinear n-gram TF-IDF vectorization, body-text misinformation signal heuristics, and web-scraping domain analysis, VERITAS detects fabrication, medical claims, sensational clickbait, and hyper-partisan bias with high accuracy.

## 🖼️ Application Interface

<p align="center">
  <img src="assets/dashboard_preview.png" alt="VERITAS URL Credibility Scraper Dashboard Preview" width="100%" />
  <br />
  <em>Figure 1: VERITAS URL Credibility Scraper & Glassmorphic Analytics Dashboard</em>
</p>

---

## 🏗️ System Architecture

VERITAS is built on a multi-tiered, decoupled client-server architecture designed for high throughput, low-latency analysis, and modular extensibility.

```mermaid
graph TD
    %% User & Client Layer
    subgraph ClientLayer ["🖥️ Presentation Layer (Frontend)"]
        UI["Glassmorphic Web Dashboard<br/>(HTML5 / CSS3 / Vanilla JS)"]
        TextModule["Text Analyzer UI"]
        URLModule["URL Inspector UI"]
        WorkbenchModule["Model Workbench UI"]
    end

    %% API Gateway Layer
    subgraph APILayer ["⚡ API Gateway & Server (FastAPI)"]
        API["FastAPI REST Engine<br/>(App Gateway & CORS Middleware)"]
        StatusEP["/api/status"]
        AnalyzeEP["/api/analyze"]
        ScrapeEP["/api/scrape"]
        MetricsEP["/api/metrics"]
        TrainEP["/api/train"]
    end

    %% Core Processing Layer
    subgraph EngineLayer ["🧠 Analytics & ML Intelligence Suite"]
        MLClassifier["<b>ML Classification Engine</b><br/>• TF-IDF Vectorizer (1-3 N-grams)<br/>• Calibrated Logistic Regression"]
        StylisticsEngine["<b>Stylistics & Signal Engine</b><br/>• Flesch Readability Score<br/>• Misinformation Signal Scanner<br/>• Clickbait Detector<br/>• Sentiment Analysis"]
        ScraperEngine["<b>Web Scraper Engine</b><br/>• BeautifulSoup4 Parser<br/>• Article Metadata & Body Extraction"]
    end

    %% Data & Storage Layer
    subgraph DataLayer ["💾 Data & Storage Layer"]
        DomainDB["Domain Credibility DB<br/>(domain_db.json)"]
        DatasetCSV["Corpus Dataset<br/>(fake_or_real_news.csv)"]
        ModelArtifacts["Serialized ML Model<br/>(custom_model.joblib)"]
    end

    %% Relationships & Flow
    UI -->|HTTP POST JSON| AnalyzeEP
    UI -->|HTTP POST JSON| ScrapeEP
    UI -->|HTTP GET/POST| MetricsEP
    
    AnalyzeEP --> MLClassifier
    AnalyzeEP --> StylisticsEngine
    
    ScrapeEP --> ScraperEngine
    ScrapeEP --> DomainDB
    ScraperEngine -->|Extracted Text| AnalyzeEP
    
    TrainEP --> MLClassifier
    DatasetCSV -->|Training Data| MLClassifier
    MLClassifier -->|Save / Load| ModelArtifacts
    
    AnalyzeEP -->|Composite Verdict & Diagnostics| UI
    ScrapeEP -->|Article Data & Domain Trust| UI
```

### Architectural Breakdown

1. **Presentation Layer (Frontend)**:
   - **Responsive Glassmorphic UI**: High-contrast, accessibility-focused web interface built with modern CSS grid/flexbox layouts and interactive dynamic gauge charts.
   - **Modular Views**: Separate interactive tabs for raw text analysis, web page scraping, and real-time machine learning workbench monitoring.

2. **API Gateway Layer (FastAPI)**:
   - High-performance asynchronous RESTful API routes handling data validation (`Pydantic`), CORS headers, and cross-module request orchestration.

3. **Analytics & Machine Learning Intelligence Engine**:
   - **Calibrated Classifier**: Sublinear TF-IDF feature extraction (unigrams, bigrams, trigrams) combined with `CalibratedClassifierCV` (Logistic Regression) providing true probabilistic confidence scores.
   - **Heuristic Misinformation Engine**: Detects meta-fabrication patterns, unverified health claims, conspiracy terminology, uppercase emphasis ratio, and text readability indexes.
   - **Web Scraper Engine**: Resilience-focused HTTP scraper utilizing `BeautifulSoup4` to extract titles, authors, pub dates, thumbnails, and core text content from target URLs.

4. **Data & Persistence Layer**:
   - **Credibility Index Database**: JSON store mapping known media domains to verification flags, trust scores, and bias categories.
   - **Serialized Artifacts**: Model weights, vocabulary indices, and performance statistics preserved via Joblib for zero-latency inference startup.

---

## 🌟 Key Features

1. **📄 Article Text Credibility Analyzer**:
   - **Calibrated ML Classifier**: Sublinear TF-IDF (unigrams, bigrams, trigrams) paired with a 5-fold `CalibratedClassifierCV` Logistic Regression model trained on 1,000 diverse samples.
   - **Body Text Misinformation Signal Engine**: Scans content for meta-fabrication disclaimers (*"fictional research group"*, *"fabricated health report"*), unverified miracle claims (*"completely prevents diabetes"*, *"100% guarantee"*), instant weight loss scams (*"burn 1,000 calories in 10 minutes"*), and conspiracy tropes.
   - **Stylistic & Sentiment Diagnostics**: Computes Flesch Reading Ease readability scores, uppercase word ratios, punctuation density per 1,000 characters, and sentiment polarity.
   - **Clickbait Detector**: Rule-based headline pattern matcher identifying listicle triggers, clickbait phrasing, and sensational punctuation.

2. **🔗 URL Inspector & Web Scraper**:
   - Programmatically scrapes article headlines, authors, publication dates, thumbnail images, and body text using `BeautifulSoup4`.
   - Cross-references source domains against a local **Credibility Database** mapping trustworthiness scores and category ratings (e.g., *High Trust*, *Satire*, *State Media*, *Conspiracy*).

3. **📊 Model Training Workbench**:
   - Real-time performance evaluation displaying Accuracy, Precision, Recall, and F1-Score metrics.
   - Interactive 2x2 Confusion Matrix visualization (True Positives, False Positives, True Negatives, False Negatives).
   - One-click dataset re-training button with real-time terminal logs printed to an embedded console.

---

## 📁 Project Directory Structure

```
fake_news_detector/
├── assets/
│   └── dashboard_preview.png   # Project interface preview image
├── data/
│   ├── generate_dataset.py     # Corpus dataset generator (1,000 balanced records)
│   └── fake_or_real_news.csv   # Labeled dataset CSV (REAL / FAKE)
├── backend/
│   ├── app.py                  # FastAPI backend server with CORS & API endpoints
│   ├── classifier.py           # ML training, TF-IDF vectorization, and prediction logic
│   ├── stylistics.py           # Readability, sentiment, clickbait, and misinformation signals
│   ├── scraper.py              # BeautifulSoup article extractor & domain parser
│   ├── domain_db.json          # Media domain credibility & trust database
│   ├── requirements.txt        # Backend Python dependencies list
│   └── test_backend.py         # Automated unit & integration test suite
├── frontend/
│   ├── index.html              # Glassmorphic responsive dashboard markup
│   ├── styles.css              # Custom styling, dark mode toggle & CSS variables
│   └── app.js                  # Client state controller, API bindings & dynamic gauges
├── run.py                      # One-click startup runner with automatic hot-reloading
└── README.md                   # Technical project documentation
```

---

## 🚀 Quickstart & Installation

### Prerequisites
- **Python**: Version 3.8 or higher installed on your machine.
- **Web Browser**: Chrome, Firefox, Edge, or Safari.

### 1-Click Launch (Recommended)
Run the automated launch script from the project root directory:

```bash
python run.py
```

The startup script will automatically:
1. Check for required dependencies (`fastapi`, `uvicorn`, `scikit-learn`, `pandas`, `numpy`, `beautifulsoup4`, `requests`) and install any missing packages via `pip`.
2. Launch the FastAPI Uvicorn server on `http://127.0.0.1:8000` with hot-reloading enabled (`--reload`).
3. Automatically open the web dashboard in your default browser.

### Manual Setup (Alternative)
If you prefer starting the backend and frontend separately:

1. **Install Dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

2. **Generate Dataset & Train Model**:
   ```bash
   cd data
   python generate_dataset.py
   cd ../backend
   python classifier.py
   ```

3. **Start FastAPI Backend Server**:
   ```bash
   cd backend
   python app.py
   ```

4. **Launch Frontend**: Open `frontend/index.html` directly in your browser.

---

## 🔌 API Reference

### `POST /api/analyze`
Analyzes raw article text and returns credibility metrics.
```json
// Request Body
{
  "title": "Article Headline",
  "text": "Full article body content..."
}
```

### `POST /api/scrape`
Scrapes a news article URL and returns text analysis integrated with domain trust scores.
```json
// Request Body
{
  "url": "https://example.com/news-article"
}
```

### `GET /api/status`
Returns backend health, custom ML model status, and server state.

### `GET /api/metrics`
Returns current model evaluation metrics (Accuracy, Precision, Recall, F1, Confusion Matrix).

### `POST /api/train`
Triggers full model retraining on `data/fake_or_real_news.csv` and returns updated metrics.

---

## 🧪 Testing & Verification

Run the automated integration test suite to verify all backend modules (Classifier, Stylistics, Scraper):

```bash
python backend/test_backend.py
```

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for more information.
