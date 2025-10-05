import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse

def extract_text_from_url(url):
    """Extract readable text content from a URL"""
    try:
        # Validate URL
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError("Invalid URL format")
        
        # Set headers to mimic a browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Fetch the webpage
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer", "aside"]):
            script.decompose()
        
        # Extract text from common content containers
        content_selectors = [
            'article', 'main', '.content', '.post', '.entry',
            '[role="main"]', '.article-body', '.post-content'
        ]
        
        text_content = ""
        
        # Try to find main content area
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                text_content = ' '.join([elem.get_text() for elem in elements])
                break
        
        # Fallback to body if no specific content area found
        if not text_content:
            body = soup.find('body')
            if body:
                text_content = body.get_text()
        
        # Clean up the text
        text_content = re.sub(r'\s+', ' ', text_content)  # Replace multiple whitespace
        text_content = text_content.strip()
        
        # Extract title
        title_tag = soup.find('title')
        title = title_tag.get_text().strip() if title_tag else "Extracted Content"
        
        return {
            'title': title,
            'text': text_content,
            'url': url,
            'word_count': len(text_content.split())
        }
        
    except requests.RequestException as e:
        raise Exception(f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        raise Exception(f"Error extracting text: {str(e)}")

def is_valid_url(url):
    """Check if URL is valid and accessible"""
    try:
        parsed = urlparse(url)
        return bool(parsed.scheme and parsed.netloc)
    except:
        return False