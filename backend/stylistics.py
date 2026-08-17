import re

# Simple list of positive/negative words for the fallback sentiment analyzer
POSITIVE_WORDS = {
    'good', 'great', 'excellent', 'amazing', 'wonderful', 'positive', 'trustworthy',
    'verify', 'confirm', 'proven', 'effective', 'successful', 'development', 'grow',
    'progress', 'benefit', 'support', 'peace', 'scientific', 'discovery', 'research'
}

NEGATIVE_WORDS = {
    'bad', 'worse', 'worst', 'fake', 'hoax', 'conspiracy', 'shocking', 'suppress',
    'banned', 'secret', 'clones', 'lie', 'liar', 'deceive', 'manipulate', 'warn',
    'warning', 'danger', 'alert', 'crisis', 'fail', 'failure', 'collapse', 'corrupt',
    'corruption', 'disaster', 'scare', 'fear', 'threat', 'weapons', 'destruction'
}

CLICKBAIT_TRIGGERS = [
    r"\b(\d+)\s+(ways|reasons|things|secrets|methods|habits)\b",
    r"\byou\s+won't\s+believe\b",
    r"\bwhat\s+happens\s+next\b",
    r"\bshocking\s+truth\b",
    r"\bhidden\s+from\s+you\b",
    r"\bbig\s+pharma\b",
    r"\bdeep\s+state\b",
    r"\bdoctors\s+hate\b",
    r"\bsecret\s+cure\b",
    r"\bwill\s+blow\s+your\s+mind\b",
    r"\bgo\s+viral\b",
    r"\braw\s+footage\b",
    r"\bbanned\s+from\b",
    r"\bsee\s+the\s+evidence\b",
    r"\bthis\s+is\s+the\s+end\b",
    r"\bthis\s+simple\s+ingredient\b",
    r"\bdo\s+this\s+immediately\b"
]

FABRICATION_TRIGGERS = [
    (r"\bfictional\s+.*?(research|group|study|article|report|news|author)\b", "Explicit meta-fabrication marker ('fictional research/report')"),
    (r"\bfabricated\s+.*?(article|report|study|claim|news|story|health)\b", "Explicit fabrication disclaimer ('fabricated health report')"),
    (r"\bcompletely\s+prevents?\b", "Unsubstantiated absolute prevention claim ('completely prevents')"),
    (r"\b(100%|completely|absolute)\s*guarantee(d)?\b", "Absolutist guarantee claim ('guaranteed result')"),
    (r"\bguaranteed\s+.*?(method|way|remedy|cure|solution|result|weight\s+loss)\b", "Unsubstantiated guarantee claim ('guaranteed weight loss method')"),
    (r"\b(rapid|instant|fast)\s+weight\s+loss\b", "Sensational weight loss claim ('rapid weight loss')"),
    (r"\bburn(s|ing)?\s+.*?(calories|fat)\s+(within|in)\b", "Implausible instant calorie/fat burn claim ('burns calories within minutes')"),
    (r"\beliminates?\s+the\s+need\s+for\s+(medication|insulin|doctors|drugs|treatment|exercise|diet)\b", "Dangerous health claim ('eliminates need for medication/diet')"),
    (r"\bmiracle\s+(cure|drink|remedy|extract|pill|diet)\b", "Sensational miracle remedy claim ('miracle cure/drink')"),
    (r"\bhidden\s+by\s+big\s+pharma\b", "Conspiracy trope ('hidden by big pharma')"),
    (r"\bcures?\s+(in|within)\s+(\d+)\s+(hours|minutes|days)\b", "Implausible instant cure timeline"),
    (r"\bsecret\s+(clinical\s+trial|root|remedy|drink|laboratory)\b", "Unverified secret remedy claim"),
    (r"\bshare\s+(this\s+)?(before|with\s+everyone|with\s+your\s+family)\b", "Virality/fear coercion trigger")
]

def count_syllables(word):
    """Simple syllable counting heuristic."""
    word = word.lower()
    if len(word) <= 3:
        return 1
    word = re.sub(r'es$', '', word)
    word = re.sub(r'ed$', '', word)
    word = re.sub(r'e$', '', word)
    vowels = re.findall(r'[aeiouy]+', word)
    return max(1, len(vowels))

def calculate_readability(text):
    """Calculates Flesch Reading Ease score. Higher is easier; lower is more academic."""
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    num_sentences = max(1, len(sentences))
    
    words = re.findall(r'\b\w+\b', text)
    num_words = max(1, len(words))
    
    syllables = sum(count_syllables(w) for w in words)
    
    fre = 206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (syllables / num_words)
    fre = max(0, min(100, fre))
    
    if fre >= 90:
        difficulty = "Very Easy (5th Grade)"
    elif fre >= 80:
        difficulty = "Easy (6th Grade)"
    elif fre >= 70:
        difficulty = "Fairly Easy (7th Grade)"
    elif fre >= 60:
        difficulty = "Standard (8th-9th Grade)"
    elif fre >= 50:
        difficulty = "Fairly Difficult (High School)"
    elif fre >= 30:
        difficulty = "Difficult (College)"
    else:
        difficulty = "Very Difficult (College Graduate)"
        
    return {
        "score": round(fre, 2),
        "difficulty": difficulty
    }

def analyze_sentiment(text):
    """Analyzes text sentiment using NLTK VADER if available, otherwise falls back to a local rules engine."""
    try:
        import nltk
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        try:
            sia = SentimentIntensityAnalyzer()
        except LookupError:
            nltk.download('vader_lexicon', quiet=True)
            sia = SentimentIntensityAnalyzer()
            
        scores = sia.polarity_scores(text)
        polarity = scores['compound']
        sentiment = "Positive" if polarity >= 0.05 else ("Negative" if polarity <= -0.05 else "Neutral")
            
        return {
            "polarity": polarity,
            "sentiment": sentiment,
            "positive": scores['pos'],
            "negative": scores['neg'],
            "neutral": scores['neu']
        }
    except Exception:
        words = re.findall(r'\b\w+\b', text.lower())
        pos_count = sum(1 for w in words if w in POSITIVE_WORDS)
        neg_count = sum(1 for w in words if w in NEGATIVE_WORDS)
        
        total = max(1, pos_count + neg_count)
        polarity = (pos_count - neg_count) / total
        
        if len(words) > 0:
            scale = min(1.0, (pos_count + neg_count) / (len(words) * 0.1 + 1))
            polarity *= scale
            
        sentiment = "Positive" if polarity >= 0.1 else ("Negative" if polarity <= -0.1 else "Neutral")
            
        pos_ratio = pos_count / max(1, len(words))
        neg_ratio = neg_count / max(1, len(words))
        
        return {
            "polarity": round(polarity, 3),
            "sentiment": sentiment,
            "positive": round(pos_ratio, 3),
            "negative": round(neg_ratio, 3),
            "neutral": round(1.0 - pos_ratio - neg_ratio, 3)
        }

def calculate_clickbait_score(headline):
    """Returns a clickbait probability score (0-100%) based on headline structure and triggers."""
    score = 0
    headline_lower = headline.lower()
    
    matched_triggers = 0
    for trigger in CLICKBAIT_TRIGGERS:
        if re.search(trigger, headline_lower):
            score += 25
            matched_triggers += 1
            
    excl_count = headline.count('!')
    if excl_count > 0:
        score += min(20, excl_count * 10)
        
    words = headline.split()
    all_caps_words = sum(1 for w in words if re.sub(r'[^\w]', '', w).isupper() and len(re.sub(r'[^\w]', '', w)) > 1 and re.sub(r'[^\w]', '', w).isalpha())
    if len(words) > 0 and (all_caps_words / len(words)) > 0.3:
        score += 20
            
    if headline.endswith('?'):
        score += 15
        
    score = min(100, score)
    rating = "Highly Clickbait" if score >= 70 else ("Moderate Clickbait" if score >= 40 else ("Low Clickbait" if score >= 15 else "Not Clickbait"))
        
    return {
        "score": score,
        "rating": rating,
        "matched_triggers_count": matched_triggers
    }

def analyze_misinformation_signals(text):
    """Scans text for fabrication disclaimers, medical miracle claims, and conspiracy triggers."""
    text_lower = text.lower()
    score = 0
    detected_signals = []
    
    for pattern, description in FABRICATION_TRIGGERS:
        if re.search(pattern, text_lower):
            score += 30
            detected_signals.append(description)
            
    score = min(100, score)
    return {
        "misinformation_risk_score": score,
        "detected_signals": detected_signals
    }

def analyze_stylistics(text, headline=""):
    """Performs full stylistic and misinformation signal check on news content and headline."""
    words = text.split()
    num_words = max(1, len(words))
    
    caps_words = sum(1 for w in words if re.sub(r'[^\w]', '', w).isupper() and len(re.sub(r'[^\w]', '', w)) > 1 and re.sub(r'[^\w]', '', w).isalpha())
    caps_ratio = caps_words / num_words
    
    chars = len(text)
    excl_count = text.count('!')
    q_count = text.count('?')
    punc_density = ((excl_count + q_count) / max(1, chars)) * 1000
    
    unique_words = len(set(w.lower() for w in words if w.isalpha()))
    lex_diversity = unique_words / num_words if num_words > 0 else 0
    
    readability = calculate_readability(text)
    sentiment = analyze_sentiment(text)
    clickbait = calculate_clickbait_score(headline) if headline else {"score": 0, "rating": "N/A", "matched_triggers_count": 0}
    misinformation = analyze_misinformation_signals(text)
    
    return {
        "caps_ratio": round(caps_ratio, 4),
        "punctuation_density_per_k": round(punc_density, 2),
        "lexical_diversity": round(lex_diversity, 4),
        "readability": readability,
        "sentiment": sentiment,
        "clickbait": clickbait,
        "misinformation": misinformation,
        "word_count": num_words
    }

if __name__ == "__main__":
    sample = "A fabricated health report claims that drinking a glass of cold water causes the body to burn exactly 1,000 calories within ten minutes."
    print(analyze_stylistics(sample))
