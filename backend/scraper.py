import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Connection': 'keep-alive'
}

def extract_domain(url):
    """Extracts the base domain name from a URL (e.g., bbc.co.uk)."""
    parsed = urlparse(url)
    domain = parsed.netloc
    # Strip 'www.' if present
    if domain.startswith('www.'):
        domain = domain[4:]
    return domain

def scrape_article(url):
    """Scrapes news article details and text body from a URL."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to fetch the URL: {str(e)}"}
        
    try:
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Extract Domain
        domain = extract_domain(url)
        
        # 2. Extract Title
        title = ""
        # Try OpenGraph
        og_title = soup.find('meta', property='og:title') or soup.find('meta', name='twitter:title')
        if og_title and og_title.get('content'):
            title = og_title['content']
        else:
            h1 = soup.find('h1')
            if h1:
                title = h1.get_text().strip()
            else:
                title = soup.title.get_text().strip() if soup.title else "Untitled Article"
                
        # 3. Extract Author
        author = "Unknown"
        author_meta = (
            soup.find('meta', name='author') or 
            soup.find('meta', property='article:author') or
            soup.find('meta', name='twitter:creator')
        )
        if author_meta and author_meta.get('content'):
            author = author_meta['content']
        else:
            # Look for common author class/id
            author_tag = soup.find(class_=re.compile(r'author|byline|writer', re.IGNORECASE))
            if author_tag:
                author = author_tag.get_text().strip()
                
        # 4. Extract Publish Date
        pub_date = "Unknown"
        date_meta = (
            soup.find('meta', property='article:published_time') or 
            soup.find('meta', name='publish-date') or
            soup.find('meta', name='pubdate') or
            soup.find('meta', property='og:pubdate')
        )
        if date_meta and date_meta.get('content'):
            pub_date = date_meta['content']
            # Clean date if ISO string
            pub_date = pub_date.split('T')[0]
        else:
            date_tag = soup.find(class_=re.compile(r'date|publish-time|time', re.IGNORECASE))
            if date_tag:
                pub_date = date_tag.get_text().strip()
                
        # 5. Extract Image URL
        image_url = ""
        img_meta = soup.find('meta', property='og:image') or soup.find('meta', name='twitter:image')
        if img_meta and img_meta.get('content'):
            image_url = img_meta['content']
            
        # 6. Extract Main Text Body
        # Remove unwanted script, style, header, footer elements
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'iframe', 'noscript']):
            element.decompose()
            
        # Try extracting from common article body tags first
        body_text = ""
        article_body = soup.find(['article', 'main']) or soup.find(class_=re.compile(r'article-body|story-body|post-content|entry-content', re.IGNORECASE))
        
        if article_body:
            paragraphs = article_body.find_all('p')
        else:
            paragraphs = soup.find_all('p')
            
        text_blocks = []
        for p in paragraphs:
            text = p.get_text().strip()
            # Clean and filter out short paragraph fragments (e.g. social share buttons, ads)
            if len(text) > 40 and not text.startswith(('Follow us', 'Read more', 'Share on', 'Copyright')):
                text_blocks.append(text)
                
        body_text = "\n\n".join(text_blocks)
        
        # If still empty, fall back to getting clean text from soup
        if not body_text.strip():
            body_text = soup.get_text()
            # Normalize whitespace
            body_text = re.sub(r'\s+', ' ', body_text).strip()
            
        # Limit to reasonable length
        if len(body_text) > 10000:
            body_text = body_text[:10000] + "... [Text truncated]"
            
        return {
            "title": title,
            "author": author,
            "publish_date": pub_date,
            "image_url": image_url,
            "domain": domain,
            "text": body_text,
            "url": url
        }
        
    except Exception as e:
        return {"error": f"Failed to parse the page content: {str(e)}"}

if __name__ == "__main__":
    # Test with standard public news URL (e.g., Reuters or BBC)
    test_url = "https://www.bbc.com/news/world-us-canada-65000000"
    print("Testing scraper...")
    result = scrape_article(test_url)
    print(result.get("title"))
    print(result.get("domain"))
    print(len(result.get("text", "")))
