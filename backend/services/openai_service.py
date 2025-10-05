import os
import logging
import re
from typing import Dict, Any, Optional, List
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(env_path)

logger = logging.getLogger(__name__)

class OpenAIServiceError(Exception):
    """Custom exception for OpenAI service errors"""
    pass

def initialize_openai():
    """Initialize the OpenAI client"""
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key or not api_key.strip() or api_key == 'your_openai_api_key_here':
        raise OpenAIServiceError(
            "OPENAI_API_KEY is not set in the .env file. "
            "Please add your OpenAI API key to the .env file."
        )
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Test the connection
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Test connection"}],
            max_tokens=10
        )
        
        if not response or not response.choices:
            raise OpenAIServiceError("Failed to get response from OpenAI API")
        
        logger.info("OpenAI API initialized successfully")
        return client
        
    except Exception as e:
        raise OpenAIServiceError(f"Failed to initialize OpenAI API: {str(e)}")

# Initialize the client when the module loads
try:
    client = initialize_openai()
except OpenAIServiceError as e:
    logger.warning(f"OpenAI API not available: {str(e)}")
    if "quota" in str(e).lower() or "429" in str(e):
        logger.info("Running in demo mode due to quota limits")
    client = None

def clean_text(text: str) -> str:
    """Clean and preprocess text"""
    if not text or not isinstance(text, str):
        return ""
    
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
    
    return text.strip()

def chunk_text(text: str, max_chunk_size: int = 3000) -> List[str]:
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
    """Build the prompt for OpenAI"""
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
        if not client:
            return {'summary': '', 'keywords': [], 'glossary': {}}
        
        # Generate summary
        summary_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "user", 
                "content": f"Please provide a concise summary of the following text:\n{text[:1000]}"
            }],
            max_tokens=150,
            temperature=0.5
        )
        
        summary = summary_response.choices[0].message.content.strip() if summary_response.choices else ""
        
        # Extract keywords
        keywords_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "user",
                "content": f"Extract the 5-10 most important keywords or key phrases from the following text. Return them as a comma-separated list:\n{text[:1000]}"
            }],
            max_tokens=100,
            temperature=0.5
        )
        
        keywords = []
        if keywords_response.choices:
            keywords_text = keywords_response.choices[0].message.content
            keywords = [k.strip() for k in keywords_text.split(',')[:10] if k.strip()]
        
        # Generate glossary
        glossary_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "user",
                "content": f"Create a simple glossary of important terms from the following text. Format as 'term: definition' with one term per line:\n{text[:1000]}"
            }],
            max_tokens=200,
            temperature=0.5
        )
        
        glossary = {}
        if glossary_response.choices:
            glossary_text = glossary_response.choices[0].message.content
            for line in glossary_text.split('\n'):
                if ':' in line:
                    term, definition = line.split(':', 1)
                    glossary[term.strip()] = definition.strip()
        
        return {
            'summary': summary,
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
    """Simplify text using OpenAI"""
    if not text or not text.strip():
        raise ValueError("No text provided for simplification")
    
    try:
        actual_level = level or simplification_level
        actual_target_language = target_language or (language if language != 'en' else None)
        
        logger.info(f"Simplifying text with level: {actual_level}, format: {output_format}, tone: {tone}")
        
        if not client:
            # Fall back to demo output
            demo_result = generate_demo_output(text, style, actual_level, output_format)
            additional_data = generate_additional_content(demo_result)
            
            # Generate demo additional data
            demo_additional = {
                'summary': 'This text has been simplified to make it easier to understand.',
                'keywords': ['simple', 'clear', 'easy', 'understand'],
                'glossary': {'complex': 'hard to understand', 'simplify': 'make easier'}
            }
            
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
        chunks = chunk_text(cleaned_text, max_chunk_size=3000)
        
        simplified_chunks = []
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Processing chunk {i+1}/{len(chunks)}")
            
            prompt = build_prompt(chunk, actual_level, tone, output_format)
            
            try:
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=4000,
                    temperature=0.3
                )
                
                if response.choices:
                    simplified_chunks.append(response.choices[0].message.content.strip())
                else:
                    simplified_chunks.append(chunk)
                    
            except Exception as e:
                logger.error(f"Error processing chunk {i+1}: {e}")
                simplified_chunks.append(chunk)
        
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
            'mode': 'openai',
            **additional_data
        }
        
    except Exception as e:
        error_msg = f"Failed to simplify text: {str(e)}"
        logger.error(error_msg, exc_info=True)
        
        if isinstance(e, (ValueError, OpenAIServiceError)):
            raise
            
        raise OpenAIServiceError(error_msg) from e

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
        return f"Key Points:\n• {'\n• '.join(key_sentences)}"
    
    if level == 'very-simple':
        return f"Easy Version:\n\n{simplified_text}\n\n✨ Made simple for everyone!"
    elif level == 'moderate':
        return f"Clearer Version:\n\n{simplified_text}\n\n📝 Simplified but complete."
    else:
        return f"Professional Version:\n\n{simplified_text}\n\n🎯 Clear and professional."

def summarize_text(text: str, language: str = "en") -> str:
    """Summarize text using OpenAI"""
    try:
        if not client:
            return f"Summary: {text[:200]}..."
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "user",
                "content": f"Summarize this text concisely:\n{text}"
            }],
            max_tokens=300,
            temperature=0.5
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise Exception(f"AI service error: {str(e)}")

def adjust_style(text: str, target_style: str, language: str = "en") -> str:
    """Adjust text style using OpenAI"""
    try:
        if not client:
            return f"Adjusted to {target_style} style:\n{text}"
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "user",
                "content": f"Rewrite this text in a {target_style} style:\n{text}"
            }],
            max_tokens=400,
            temperature=0.6
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise Exception(f"AI service error: {str(e)}")

def translate_text(text: str, target_language: str) -> str:
    """Translate text to target language using OpenAI"""
    try:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        lang_map = {
            'es': 'Spanish', 'fr': 'French', 'de': 'German', 'it': 'Italian',
            'pt': 'Portuguese', 'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean',
            'ar': 'Arabic', 'hi': 'Hindi'
        }
        
        target_lang_name = lang_map.get(target_language, target_language)
        
        if not client:
            return f"Translation to {target_lang_name}:\n\n{text}\n\n(Demo mode - API not available)"
        
        cleaned_text = clean_text(text)
        chunks = chunk_text(cleaned_text, max_chunk_size=4000)
        translated_chunks = []
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Translating chunk {i+1}/{len(chunks)} to {target_lang_name}")
            
            try:
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{
                        "role": "user",
                        "content": f"Translate the following text to {target_lang_name}. Keep the same structure and formatting. Only return the translation:\n\n{chunk}"
                    }],
                    max_tokens=4000,
                    temperature=0.1
                )
                
                if response.choices:
                    translated_chunks.append(response.choices[0].message.content.strip())
                else:
                    translated_chunks.append(f"Translation to {target_lang_name}: {chunk}")
                    
            except Exception as e:
                logger.error(f"Error translating chunk {i+1}: {e}")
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