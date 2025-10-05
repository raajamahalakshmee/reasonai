import os
import logging
import re
from typing import Dict, Any, Optional, List
import requests
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(env_path)

logger = logging.getLogger(__name__)

class OpenRouterServiceError(Exception):
    """Custom exception for OpenRouter service errors"""
    pass

def initialize_openrouter():
    """Initialize the OpenRouter client"""
    api_key = os.getenv('OPENROUTER_API_KEY')
    
    if not api_key or not api_key.strip() or api_key == 'your_openrouter_api_key_here':
        raise OpenRouterServiceError(
            "OPENROUTER_API_KEY is not set in the .env file. "
            "Please add your OpenRouter API key to the .env file."
        )
    
    try:
        # Test the connection
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        test_data = {
            "model": "openai/gpt-3.5-turbo",
            "messages": [{"role": "user", "content": "Test"}],
            "max_tokens": 10
        }
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('choices'):
                logger.info("OpenRouter API initialized successfully")
                return api_key
            else:
                logger.warning(f"OpenRouter API returned no choices: {result}")
                raise OpenRouterServiceError("API test returned no choices")
        else:
            logger.warning(f"OpenRouter API test failed: {response.status_code} - {response.text}")
            # Don't raise error, let it fall back to demo mode
            raise OpenRouterServiceError(f"API test failed: {response.status_code}")
        
    except Exception as e:
        raise OpenRouterServiceError(f"Failed to initialize OpenRouter API: {str(e)}")

# Initialize the client when the module loads
try:
    api_key = initialize_openrouter()
    logger.info("OpenRouter API initialized successfully")
except OpenRouterServiceError as e:
    logger.warning(f"OpenRouter API not available: {str(e)}")
    logger.info("Running in demo mode")
    api_key = None
except Exception as e:
    logger.error(f"Unexpected error initializing OpenRouter: {str(e)}")
    api_key = None

def make_openrouter_request(messages: List[Dict], max_tokens: int = 1000, model: str = "openai/gpt-3.5-turbo"):
    """Make a request to OpenRouter API"""
    if not api_key:
        return None
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.3
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('choices') and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                logger.info(f"OpenRouter API success: {len(content)} chars returned")
                return content
            else:
                logger.warning("OpenRouter API returned empty choices")
                return None
        else:
            logger.error(f"OpenRouter API error: {response.status_code} - {response.text[:200]}")
            return None
        
    except Exception as e:
        logger.error(f"OpenRouter request error: {str(e)}")
        return None

def clean_text(text: str) -> str:
    """Clean and preprocess text"""
    if not text or not isinstance(text, str):
        return ""
    
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
    
    return text.strip()

def chunk_text(text: str, max_chunk_size: int = 2000) -> List[str]:
    """Split text into chunks"""
    if not text:
        return []
    
    text = ' '.join(text.split())
    
    if len(text) <= max_chunk_size:
        return [text]
    
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        if len(sentence) > max_chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""
            for i in range(0, len(sentence), max_chunk_size):
                chunks.append(sentence[i:i+max_chunk_size])
        elif len(current_chunk) + len(sentence) + 1 <= max_chunk_size:
            current_chunk = (current_chunk + " " + sentence).strip()
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = sentence
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks

def build_prompt(text: str, level: str, tone: str, output_format: str) -> str:
    """Build the prompt for OpenRouter"""
    level_instructions = {
        'very-simple': "Simplify this text for a 5-year-old child. Use very simple words, short sentences, and explain everything clearly.",
        'moderate': "Simplify this text for a 10-year-old. Use simple but complete explanations and avoid jargon.",
        'professional': "Create a clear, professional version that removes jargon while keeping all important details."
    }
    
    tone_instructions = {
        'friendly': "Use a warm, helpful tone.",
        'formal': "Use professional language.",
        'academic': "Use clear, precise language."
    }
    
    format_instructions = {
        'simplified': "Provide a simplified version of the text.",
        'summary': "Provide a concise summary of the key points.",
        'glossary': "Extract key terms and provide simple definitions.",
        'keywords': "Extract the most important keywords and phrases."
    }
    
    prompt = f"""
    {level_instructions.get(level, level_instructions['moderate'])}
    {tone_instructions.get(tone, tone_instructions['friendly'])}
    {format_instructions.get(output_format, format_instructions['simplified'])}
    
    IMPORTANT: Keep ALL the information from the original text. Do not skip any content, questions, or details. Just make the language simpler and clearer.
    
    Text to process:
    {text}
    """
    
    return prompt.strip()

def generate_additional_content(text: str) -> Dict[str, Any]:
    """Generate additional content like glossary, keywords, and summary"""
    try:
        if not api_key:
            return {'summary': '', 'keywords': [], 'glossary': {}}
        
        # Generate summary
        summary_messages = [{"role": "user", "content": f"Please provide a concise summary of the following text:\n{text[:1000]}"}]
        summary = make_openrouter_request(summary_messages, max_tokens=150)
        
        # Extract keywords
        keywords_messages = [{"role": "user", "content": f"Extract the 5-10 most important keywords from this text. Return only the keywords separated by commas:\n{text[:1000]}"}]
        keywords_text = make_openrouter_request(keywords_messages, max_tokens=100)
        keywords = []
        if keywords_text:
            keywords = [k.strip() for k in keywords_text.split(',')[:10] if k.strip()]
        
        # Generate glossary
        glossary_messages = [{"role": "user", "content": f"Create a simple glossary of important terms from this text. Format as 'term: definition' with one term per line:\n{text[:1000]}"}]
        glossary_text = make_openrouter_request(glossary_messages, max_tokens=200)
        glossary = {}
        if glossary_text:
            for line in glossary_text.split('\n'):
                if ':' in line:
                    term, definition = line.split(':', 1)
                    glossary[term.strip()] = definition.strip()
        
        return {
            'summary': summary or '',
            'keywords': keywords,
            'glossary': glossary
        }
        
    except Exception as e:
        logger.error(f"Error generating additional content: {str(e)}")
        return {'summary': '', 'keywords': [], 'glossary': {}}

def simplify_text(
    text: str, 
    style: str = "moderate", 
    language: str = "en",
    simplification_level: str = "moderate", 
    tone: str = "friendly",
    output_format: str = "simplified",
    level: str = None,
    target_language: str = None
) -> Dict[str, Any]:
    """Simplify text using OpenRouter"""
    if not text or not text.strip():
        raise ValueError("No text provided for simplification")
    
    try:
        actual_level = level or simplification_level
        actual_target_language = target_language or (language if language != 'en' else None)
        
        logger.info(f"Simplifying text with level: {actual_level}, format: {output_format}, tone: {tone}")
        
        if not api_key:
            # Fall back to enhanced demo output
            demo_result = generate_demo_output(text, style, actual_level, output_format)
            
            # Generate contextual additional data based on the input
            demo_additional = generate_demo_additional_content(text, actual_level)
            
            return {
                'result': demo_result,
                'status': 'success',
                'level': actual_level,
                'tone': tone,
                'format': output_format,
                'target_language': actual_target_language or 'en',
                'mode': 'demo',
                **demo_additional
            }
        
        # Clean and chunk the text
        cleaned_text = clean_text(text)
        chunks = chunk_text(cleaned_text, max_chunk_size=2000)
        
        simplified_chunks = []
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Processing chunk {i+1}/{len(chunks)}")
            
            prompt = build_prompt(chunk, actual_level, tone, output_format)
            messages = [{"role": "user", "content": prompt}]
            
            result = make_openrouter_request(messages, max_tokens=2000)
            
            if result:
                simplified_chunks.append(result.strip())
            else:
                # Fallback to demo for this chunk
                simplified_chunks.append(generate_demo_output(chunk, style, actual_level, output_format))
        
        # Combine chunks
        result = '\n\n'.join(simplified_chunks)
        
        # Generate additional content
        additional_data = generate_additional_content(result)
        
        # Translate if needed
        if actual_target_language and actual_target_language != 'en':
            result = translate_text(result, actual_target_language)
        
        return {
            'result': result,
            'status': 'success',
            'level': actual_level,
            'tone': tone,
            'format': output_format,
            'target_language': actual_target_language or 'en',
            'mode': 'openrouter',
            **additional_data
        }
        
    except Exception as e:
        error_msg = f"Failed to simplify text: {str(e)}"
        logger.error(error_msg, exc_info=True)
        
        if isinstance(e, (ValueError, OpenRouterServiceError)):
            raise
            
        raise OpenRouterServiceError(error_msg) from e

def generate_demo_additional_content(text: str, level: str) -> Dict[str, Any]:
    """Generate contextual demo additional content"""
    # Extract some real keywords from the text
    words = text.lower().split()
    common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'}
    
    keywords = []
    for word in words:
        clean_word = word.strip('.,!?;:"()[]{}').lower()
        if len(clean_word) > 4 and clean_word not in common_words and clean_word not in keywords:
            keywords.append(clean_word.title())
        if len(keywords) >= 6:
            break
    
    # Generate contextual summary
    if 'artificial intelligence' in text.lower() or 'machine learning' in text.lower():
        summary = "This text discusses AI and machine learning technologies and their applications."
        if not keywords:
            keywords = ['AI', 'Machine Learning', 'Technology', 'Research']
    elif 'medical' in text.lower() or 'health' in text.lower():
        summary = "This text covers medical or healthcare topics and procedures."
        if not keywords:
            keywords = ['Medical', 'Health', 'Treatment', 'Patient']
    elif 'legal' in text.lower() or 'contract' in text.lower():
        summary = "This text contains legal information and contractual terms."
        if not keywords:
            keywords = ['Legal', 'Contract', 'Agreement', 'Terms']
    else:
        summary = "This text has been processed and simplified for better understanding."
        if not keywords:
            keywords = ['Information', 'Content', 'Details', 'Important']
    
    # Generate simple glossary
    glossary = {}
    if 'neural networks' in text.lower():
        glossary['Neural Networks'] = 'Computer systems that learn like the human brain'
    if 'transformer' in text.lower():
        glossary['Transformer'] = 'A type of AI model good at understanding language'
    if 'methodology' in text.lower():
        glossary['Methodology'] = 'The way something is done or studied'
    if 'benchmark' in text.lower():
        glossary['Benchmark'] = 'A standard way to test and compare performance'
    
    return {
        'summary': summary,
        'keywords': keywords[:6],
        'glossary': glossary
    }

def generate_demo_output(text: str, style: str, level: str, output_format: str) -> str:
    """Generate demo output when API is not available"""
    
    # Enhanced word replacements
    replacements = {
        'utilize': 'use', 'facilitate': 'help', 'demonstrate': 'show', 'implement': 'do',
        'subsequently': 'then', 'therefore': 'so', 'however': 'but', 'furthermore': 'also',
        'significant': 'important', 'substantial': 'large', 'comprehensive': 'complete',
        'aforementioned': 'mentioned', 'indemnify': 'protect', 'pursuant': 'according to',
        'methodology': 'method', 'optimization': 'improvement', 'configuration': 'setup',
        'myocardial infarction': 'heart attack', 'percutaneous': 'through skin',
        'coronary artery': 'heart blood vessel', 'intervention': 'treatment',
        'anti-platelet therapy': 'blood thinner', 'acute': 'sudden', 'secondary to': 'caused by',
        'occlusion': 'blockage', 'indicated': 'needed', 'adjunctive': 'additional'
    }
    
    # Apply replacements
    simplified_text = text
    for complex_word, simple_word in replacements.items():
        pattern = r'\b' + re.escape(complex_word) + r'\b'
        simplified_text = re.sub(pattern, simple_word, simplified_text, flags=re.IGNORECASE)
    
    # Break long sentences for very-simple level
    if level == 'very-simple':
        sentences = re.split(r'[.!?]+', simplified_text)
        new_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            words = sentence.split()
            if len(words) > 12:
                mid = len(words) // 2
                new_sentences.append(' '.join(words[:mid]) + '.')
                new_sentences.append(' '.join(words[mid:]) + '.')
            else:
                new_sentences.append(sentence + '.')
        simplified_text = ' '.join(new_sentences)
    
    # Format output
    if output_format == 'summary':
        sentences = re.split(r'[.!?]+', simplified_text)
        key_sentences = [s.strip() for s in sentences[:3] if s.strip()]
        return f"Key Points:\n• {chr(10).join(['• ' + s for s in key_sentences])}"
    
    if level == 'very-simple':
        return f"Easy Version:\n\n{simplified_text}\n\n✨ Made simple for everyone!"
    elif level == 'moderate':
        return f"Clearer Version:\n\n{simplified_text}\n\n📝 Simplified but complete."
    else:
        return f"Professional Version:\n\n{simplified_text}\n\n🎯 Clear and professional."

def summarize_text(text: str, language: str = "en") -> str:
    """Summarize text using OpenRouter"""
    try:
        if not api_key:
            return f"Summary: {text[:200]}..."
        
        messages = [{"role": "user", "content": f"Summarize this text concisely:\n{text}"}]
        result = make_openrouter_request(messages, max_tokens=300)
        
        return result or f"Summary: {text[:200]}..."
    except Exception as e:
        raise Exception(f"AI service error: {str(e)}")

def adjust_style(text: str, target_style: str, language: str = "en") -> str:
    """Adjust text style using OpenRouter"""
    try:
        if not api_key:
            return f"Adjusted to {target_style} style:\n{text}"
        
        messages = [{"role": "user", "content": f"Rewrite this text in a {target_style} style:\n{text}"}]
        result = make_openrouter_request(messages, max_tokens=400)
        
        return result or f"Adjusted to {target_style} style:\n{text}"
    except Exception as e:
        raise Exception(f"AI service error: {str(e)}")

def translate_text(text: str, target_language: str) -> str:
    """Translate text to target language using OpenRouter"""
    try:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        lang_map = {
            'es': 'Spanish', 'fr': 'French', 'de': 'German', 'it': 'Italian',
            'pt': 'Portuguese', 'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean',
            'ar': 'Arabic', 'hi': 'Hindi'
        }
        
        target_lang_name = lang_map.get(target_language, target_language)
        
        if not api_key:
            # Provide actual demo translations
            demo_translation = get_demo_translation(text, target_language, target_lang_name)
            return demo_translation
        
        cleaned_text = clean_text(text)
        chunks = chunk_text(cleaned_text, max_chunk_size=2000)
        translated_chunks = []
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Translating chunk {i+1}/{len(chunks)} to {target_lang_name}")
            
            messages = [{"role": "user", "content": f"Translate the following text to {target_lang_name}. Keep the same structure and formatting. Only return the translation:\n\n{chunk}"}]
            result = make_openrouter_request(messages, max_tokens=2000)
            
            if result:
                translated_chunks.append(result.strip())
            else:
                translated_chunks.append(f"Translation to {target_lang_name}: {chunk}")
        
        return '\n\n'.join(translated_chunks)
    
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        lang_map = {
            'es': 'Spanish', 'fr': 'French', 'de': 'German', 'it': 'Italian',
            'pt': 'Portuguese', 'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean',
            'ar': 'Arabic', 'hi': 'Hindi'
        }
        target_lang_name = lang_map.get(target_language, target_language)
        return f"Translation to {target_lang_name}:\n\n{text}\n\n(Demo mode - API error: {str(e)})"