import os
import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")
DATASET_PATH = os.path.join(BASE_DIR, "..", "data", "fake_or_real_news.csv")

# Transformers Lazy Loader (Disabled per request)
_hf_pipeline = None
has_transformers = False

def get_hf_pipeline():
    return None

def train_custom_model():
    """Trains an enhanced TF-IDF + Calibrated LogisticRegression classifier on the dataset."""
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}. Please generate it first.")
        
    df = pd.read_csv(DATASET_PATH)
    
    df['title'] = df['title'].fillna('')
    df['text'] = df['text'].fillna('')
    df['full_text'] = df['title'] + " " + df['text']
    
    X_train, X_test, y_train, y_test = train_test_split(
        df['full_text'], df['label'], test_size=0.2, random_state=42, stratify=df['label']
    )
    
    # Rich TF-IDF Vectorizer with sublinear scaling, unigrams, bigrams, and trigrams
    vectorizer = TfidfVectorizer(
        stop_words='english',
        max_features=10000,
        ngram_range=(1, 3),
        sublinear_tf=True,
        strip_accents='unicode'
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    # Calibrated Classifier for robust probability estimates
    base_clf = LogisticRegression(C=2.0, max_iter=1000, random_state=42, class_weight='balanced')
    model = CalibratedClassifierCV(estimator=base_clf, cv=5)
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    acc = accuracy_score(y_test, y_pred)
    
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary', pos_label='FAKE')
    cm = confusion_matrix(y_test, y_pred, labels=['REAL', 'FAKE'])
    tn, fp, fn, tp = cm.ravel()
    
    # Save model and vectorizer
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    with open(VECTORIZER_PATH, 'wb') as f:
        pickle.dump(vectorizer, f)
        
    metrics = {
        "accuracy": float(acc),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "confusion_matrix": {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp)
        },
        "train_size": len(X_train),
        "test_size": len(X_test)
    }
    
    return metrics

def predict_custom(text):
    """Predicts news credibility using the trained custom ML model."""
    if not os.path.exists(MODEL_PATH) or not os.path.exists(VECTORIZER_PATH):
        try:
            train_custom_model()
        except Exception as e:
            return {"error": f"Model not trained and auto-training failed: {str(e)}"}
            
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    with open(VECTORIZER_PATH, 'rb') as f:
        vectorizer = pickle.load(f)
        
    text_vec = vectorizer.transform([text])
    prediction = model.predict(text_vec)[0]
    
    classes = list(model.classes_)
    probs = model.predict_proba(text_vec)[0]
    prob_dict = {classes[i]: float(probs[i]) for i in range(len(classes))}
    
    credibility = prob_dict.get('REAL', 0.5)
    fake_prob = prob_dict.get('FAKE', 0.5)
    
    return {
        "prediction": prediction,
        "credibility_score": credibility,
        "fake_probability": fake_prob,
        "real_probability": credibility
    }

def predict_deep_learning(text):
    """Deep learning model disabled per configuration."""
    return {"error": "BERT-Tiny deep learning model disabled"}

if __name__ == "__main__":
    print("Training custom model...")
    try:
        metrics = train_custom_model()
        print("Training completed. Metrics:")
        print(metrics)
        
        print("\nTesting Custom Prediction:")
        print(predict_custom("A fictional research group has announced that drinking two glasses of lemon water every morning can completely prevent diabetes in all adults."))
        print(predict_custom("The Federal Reserve kept interest rates steady at their meeting today."))
    except Exception as e:
        print(f"Error during test: {e}")
