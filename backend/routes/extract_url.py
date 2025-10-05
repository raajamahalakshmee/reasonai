from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")

class ExtractURLRequest(BaseModel):
    url: str = Field(..., description="URL to extract content from")

    @validator('url')
    def validate_url(cls, v):
        if not v or not v.strip():
            raise ValueError('URL cannot be empty')
        
        parsed = urlparse(v.strip())
        if not parsed.scheme or not parsed.netloc:
            raise ValueError('Invalid URL format')
        
        if parsed.scheme not in ['http', 'https']:
            raise ValueError('URL must use HTTP or HTTPS protocol')
        
        if len(v) > 2048:  # URL length limit
            raise ValueError('URL is too long (maximum 2048 characters)')
        
        return v.strip()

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

@router.post("/extract-url")
def extract_url_endpoint(request: ExtractURLRequest):
    try:
        logger.info(f"Received URL extraction request for: {request.url}")
        
        result = extract_text_from_url(request.url)
        
        logger.info(f"Successfully extracted {result.get('word_count', 0)} words from URL")
        return {"result": result, "status": "success"}
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except requests.RequestException as e:
        logger.error(f"Network error extracting URL: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        logger.error(f"Error in URL extraction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))