import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# Import local modules
import classifier
import scraper
import stylistics

# Base Directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOMAIN_DB_PATH = os.path.join(BASE_DIR, "domain_db.json")

app = FastAPI(title="Fake News Detection API", version="1.0.0")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input Models
class AnalysisRequest(BaseModel):
    text: str
    title: Optional[str] = ""

class ScrapeRequest(BaseModel):
    url: str

# Helper to load domain database
def load_domain_db():
    if os.path.exists(DOMAIN_DB_PATH):
        with open(DOMAIN_DB_PATH, "r") as f:
            return json.load(f)
    return {}

DOMAIN_DB = load_domain_db()

@app.get("/api/status")
def get_status():
    """Checks model availability and backend health."""
    has_custom = os.path.exists(classifier.MODEL_PATH)
    
    return {
        "status": "online",
        "custom_model_trained": has_custom,
        "deep_learning_available": False,
        "device": "N/A"
    }

@app.get("/api/metrics")
def get_metrics():
    """Returns custom model evaluation metrics. Trains model if not already trained."""
    try:
        metrics = classifier.train_custom_model()
        metrics["deep_learning_available"] = False
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch model metrics: {str(e)}")

# Helper to construct conclusive verdict payload
def generate_verdict_info(composite_score: float, custom_ml: dict, dl_res: dict, stylistics_res: dict, domain_info: Optional[dict] = None) -> dict:
    pct = round(composite_score * 100)
    
    # 1. Determine Binary Verdict (Strictly REAL or FAKE)
    if composite_score >= 0.50:
        verdict = "REAL"
        verdict_label = "REAL"
        confidence = min(99, int(50 + (composite_score - 0.5) * 98))
    else:
        verdict = "FAKE"
        verdict_label = "FAKE"
        confidence = min(99, int(50 + (0.5 - composite_score) * 98))

    # 2. Extract Key Evidence Points
    key_evidence = []
    
    # Misinformation signals (highest priority evidence)
    misinfo = stylistics_res.get("misinformation", {})
    detected_signals = misinfo.get("detected_signals", [])
    for sig in detected_signals:
        key_evidence.append({
            "type": "negative",
            "text": sig
        })
    
    # Custom ML prediction
    custom_pred = custom_ml.get("prediction", "UNKNOWN")
    custom_real_prob = int(custom_ml.get("real_probability", 0.5) * 100)
    if custom_pred == "REAL":
        key_evidence.append({
            "type": "positive",
            "text": f"Custom ML Classifier predicts Authentic ({custom_real_prob}% credibility)"
        })
    elif custom_pred == "FAKE":
        key_evidence.append({
            "type": "negative",
            "text": f"Custom ML Classifier flags content as Fake ({100 - custom_real_prob}% probability)"
        })
            
    # Stylistic highlights
    cb = stylistics_res.get("clickbait", {})
    if cb.get("score", 0) > 50:
        key_evidence.append({
            "type": "negative",
            "text": f"Sensational Clickbait Headline detected ({cb.get('score')}% intensity)"
        })
    elif cb.get("score", 0) <= 25 and cb.get("rating") != "Unrated" and verdict == "REAL":
        key_evidence.append({
            "type": "positive",
            "text": "Informative non-clickbait headline structure"
        })
        
    caps_pct = int(stylistics_res.get("caps_ratio", 0) * 100)
    if caps_pct > 15:
        key_evidence.append({
            "type": "negative",
            "text": f"Excessive Capitalization ratio ({caps_pct}% uppercase words)"
        })
        
    punc = stylistics_res.get("punctuation_density_per_k", 0)
    if punc > 4:
        key_evidence.append({
            "type": "negative",
            "text": f"Elevated sensational punctuation ({punc} marks/1K chars)"
        })
        
    # Domain database check if URL analysis
    if domain_info:
        cat = domain_info.get("category", "Unknown")
        trust = domain_info.get("trust_score", 50)
        if trust >= 75:
            key_evidence.append({
                "type": "positive",
                "text": f"Source domain '{domain_info.get('name')}' is indexed as High Trust ({trust}% score)"
            })
        elif trust < 45:
            key_evidence.append({
                "type": "negative",
                "text": f"Source domain '{domain_info.get('name')}' is flagged as {cat} ({trust}% trust score)"
            })

    # Default fallback evidence if empty
    if not key_evidence:
        key_evidence.append({
            "type": "neutral",
            "text": "Standard linguistic and lexical patterns evaluated"
        })

    # 3. Formulate Plain English Summary
    if verdict == "REAL":
        summary = "The content exhibits factual alignment, low sensationalism, and high model agreement."
    else:
        summary = "The content exhibits flags for fabrication, unverified miracle claims, or sensationalism."

    return {
        "verdict": verdict,
        "verdict_label": verdict_label,
        "confidence_score": confidence,
        "summary": summary,
        "key_evidence": key_evidence
    }

@app.post("/api/analyze")
def analyze_text(request: AnalysisRequest):
    """Analyzes text input using ML models and stylistic markers."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text content cannot be empty.")
        
    text = request.text
    title = request.title
    
    # 1. Custom Model Prediction
    custom_res = classifier.predict_custom(text)
    
    # 2. Deep Learning disabled per request
    dl_res = {"error": "BERT-Tiny model disabled"}
        
    # 3. Stylistic & Sentiment Analysis
    stylistic_res = stylistics.analyze_stylistics(text, headline=title)
    
    # Extract custom credibility and misinformation signals
    custom_cred = custom_res.get("credibility_score", 0.5)
    misinfo = stylistic_res.get("misinformation", {})
    misinfo_risk = misinfo.get("misinformation_risk_score", 0)
    
    # Stylistic score adjustment
    style_score = 1.0
    if misinfo_risk > 0:
        style_score -= (misinfo_risk / 100.0) * 0.80

    if stylistic_res["caps_ratio"] > 0.3:
        style_score -= 0.35
    elif stylistic_res["caps_ratio"] > 0.15:
        style_score -= 0.20

    if stylistic_res["punctuation_density_per_k"] > 15:
        style_score -= 0.35
    elif stylistic_res["punctuation_density_per_k"] > 5:
        style_score -= 0.20

    if stylistic_res["clickbait"]["score"] > 50:
        style_score -= 0.25

    style_score = max(0.0, style_score)
    
    # Calculate composite purely from Custom ML (70%) and Heuristic Stylistics (30%)
    composite = (custom_cred * 0.70) + (style_score * 0.30)

    # Severe fabrication override: cap composite credibility if custom ML predicts fake or misinfo signals found
    if custom_res.get("prediction") == "FAKE" or misinfo_risk >= 30:
        composite = min(composite, custom_cred, 0.30)
        
    composite = max(0.0, min(1.0, composite))
    
    # 5. Generate Concluded Verdict Information
    verdict_info = generate_verdict_info(composite, custom_res, dl_res, stylistic_res)
        
    return {
        "composite_credibility": round(composite, 4),
        "verdict_info": verdict_info,
        "custom_ml": custom_res,
        "deep_learning": dl_res,
        "stylistics": stylistic_res
    }

@app.post("/api/scrape")
def scrape_and_analyze(request: ScrapeRequest):
    """Scrapes a URL, checks domain trust, and returns analysis."""
    if not request.url.strip():
        raise HTTPException(status_code=400, detail="URL cannot be empty.")
        
    # Scrape
    scraped_data = scraper.scrape_article(request.url)
    if "error" in scraped_data:
        return {"error": scraped_data["error"]}
        
    # Check Domain Database
    domain = scraped_data["domain"]
    domain_info = DOMAIN_DB.get(domain.lower(), {
        "name": domain,
        "category": "Unknown",
        "trust_score": 50,
        "bias": "Unrated",
        "description": "This domain is not indexed in our local credibility database."
    })
    
    # Run full text analysis on scraped text
    analysis = analyze_text(AnalysisRequest(
        text=scraped_data["text"],
        title=scraped_data["title"]
    ))
    
    # Integrate domain trust into composite credibility score
    text_cred = analysis["composite_credibility"]
    domain_trust = domain_info["trust_score"] / 100.0
    
    scraped_composite = (text_cred * 0.7) + (domain_trust * 0.3)
    scraped_composite = round(scraped_composite, 4)
    
    # Generate Concluded Verdict Information for URL analysis
    verdict_info = generate_verdict_info(
        scraped_composite,
        analysis["text_analysis"]["custom_ml"] if "text_analysis" in analysis else analysis["custom_ml"],
        analysis["text_analysis"]["deep_learning"] if "text_analysis" in analysis else analysis["deep_learning"],
        analysis["text_analysis"]["stylistics"] if "text_analysis" in analysis else analysis["stylistics"],
        domain_info=domain_info
    )
    
    return {
        "metadata": {
            "title": scraped_data["title"],
            "author": scraped_data["author"],
            "publish_date": scraped_data["publish_date"],
            "image_url": scraped_data["image_url"],
            "domain": domain,
            "url": request.url
        },
        "domain_info": domain_info,
        "text_analysis": analysis,
        "final_credibility": scraped_composite,
        "verdict_info": verdict_info
    }

@app.post("/api/train")
def retrain_model():
    """Retrains the custom classifier and returns updated metrics."""
    try:
        metrics = classifier.train_custom_model()
        return {
            "success": True,
            "message": "Custom model retrained successfully.",
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retraining failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    if not os.path.exists(classifier.MODEL_PATH):
        print("Model file not found. Auto-training on startup...")
        try:
            classifier.train_custom_model()
        except Exception as e:
            print(f"Failed to auto-train model: {e}")
            
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
