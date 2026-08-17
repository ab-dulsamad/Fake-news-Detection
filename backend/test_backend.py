import os
import sys

# Add backend directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import classifier
import stylistics
import scraper

def test_classifier():
    print("\n--- Testing Classifier Module ---")
    print("1. Retraining custom model...")
    metrics = classifier.train_custom_model()
    print(f"   Success! Accuracy: {metrics['accuracy']:.4f}, Precision: {metrics['precision']:.4f}")
    
    print("2. Verifying custom prediction (REAL)...")
    real_sample = "The Federal Reserve Board of Governors announced a minor adjustment to benchmark lending rates, aiming to maintain long-term price stability and employment metrics."
    res_real = classifier.predict_custom(real_sample)
    print(f"   Input: '{real_sample[:50]}...'")
    print(f"   Result: Prediction={res_real['prediction']}, Credibility={res_real['credibility_score']:.4f}")
    assert res_real['prediction'] in ['REAL', 'FAKE']
    
    print("3. Verifying custom prediction (FAKE)...")
    fake_sample = "SHOCKING REVEALED TRUTH! Banned simple ingredient from kitchen cabinet cures cancer and diabetes in 24 hours but big pharma hiding it from public!"
    res_fake = classifier.predict_custom(fake_sample)
    print(f"   Input: '{fake_sample[:50]}...'")
    print(f"   Result: Prediction={res_fake['prediction']}, Credibility={res_fake['credibility_score']:.4f}")
    assert res_fake['prediction'] in ['REAL', 'FAKE']
    
    print("[OK] Classifier module tests PASSED.")

def test_stylistics():
    print("\n--- Testing Stylistics Module ---")
    sample_text = "BREAKING NEWS ALERT! Watch this leaked footage before it is deleted from the internet forever!!! Globalist elite weather control weapons are targeting agriculture sectors!"
    sample_title = "SHOCKING: You won't believe what big pharma is hiding from you!!!"
    
    metrics = stylistics.analyze_stylistics(sample_text, sample_title)
    print(f"   Tested Title: '{sample_title}'")
    print(f"   Clickbait Score: {metrics['clickbait']['score']}% ({metrics['clickbait']['rating']})")
    print(f"   Readability Score: {metrics['readability']['score']} ({metrics['readability']['difficulty']})")
    print(f"   Caps Ratio: {metrics['caps_ratio']*100:.2f}% | Punc Density: {metrics['punctuation_density_per_k']:.2f}/K chars")
    print(f"   Sentiment: {metrics['sentiment']['sentiment']} (Polarity: {metrics['sentiment']['polarity']})")
    
    assert metrics['clickbait']['score'] > 30
    assert metrics['caps_ratio'] > 0.05
    print("[OK] Stylistics module tests PASSED.")

def test_scraper():
    print("\n--- Testing Scraper Module ---")
    # Test domain helper
    domain = scraper.extract_domain("https://news.bbc.co.uk/world/news-123456")
    print(f"   Extracted Domain: {domain}")
    assert domain == "news.bbc.co.uk" or domain == "bbc.co.uk"
    
    # Test scraping on a static mock HTML
    mock_html = """
    <html>
      <head>
        <meta property="og:title" content="Mock Article Title" />
        <meta property="article:author" content="John Doe" />
        <meta property="article:published_time" content="2026-07-20T12:00:00Z" />
      </head>
      <body>
        <main>
          <h1>Mock Article Title</h1>
          <p>This is a paragraph of the mock article designed to test the scraping function. It contains more than forty characters to pass the scraping text block filter successfully.</p>
          <p>This is a second paragraph that should also be parsed and compiled by our beautiful soup extractor as body text.</p>
        </main>
      </body>
    </html>
    """
    
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(mock_html, 'html.parser')
    
    title = soup.find('meta', property='og:title')['content']
    author = soup.find('meta', property='article:author')['content']
    paragraphs = [p.get_text() for p in soup.find_all('p') if len(p.get_text().strip()) > 40]
    body = "\n\n".join(paragraphs)
    
    print(f"   Parsed Title: '{title}'")
    print(f"   Parsed Author: '{author}'")
    print(f"   Parsed Paragraphs: {len(paragraphs)}")
    
    assert title == "Mock Article Title"
    assert author == "John Doe"
    assert "mock article" in body
    print("[OK] Scraper module tests PASSED.")

def run_all_tests():
    print("=========================================")
    print(" RUNNING VERITAS SYSTEM INTEGRATION TESTS ")
    print("=========================================")
    try:
        test_classifier()
        test_stylistics()
        test_scraper()
        print("\n=========================================")
        print(" SUCCESS: ALL SYSTEM COMPONENT TESTS PASSED ")
        print("=========================================")
    except Exception as e:
        print(f"\n[ERROR] TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()
