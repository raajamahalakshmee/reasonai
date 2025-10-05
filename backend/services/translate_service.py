import os
import re
import time
import logging
import random
import json
from typing import Dict, List, Optional, Tuple, Union
from functools import wraps
from enum import Enum
from dataclasses import dataclass
import google.generativeai as genai
from langdetect import detect, LangDetectException
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('translation_service.log')
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Constants
MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 1  # seconds
MAX_TEXT_LENGTH = 5000  # characters
DEFAULT_TEMPERATURE = 0.3
MAX_OUTPUT_TOKENS = 1000

# Supported languages with their codes and display names
class Language(Enum):
    ENGLISH = ("en", "English")
    SPANISH = ("es", "Spanish")
    FRENCH = ("fr", "French")
    GERMAN = ("de", "German")
    ITALIAN = ("it", "Italian")
    PORTUGUESE = ("pt", "Portuguese")
    RUSSIAN = ("ru", "Russian")
    JAPANESE = ("ja", "Japanese")
    KOREAN = ("ko", "Korean")
    CHINESE_SIMPLIFIED = ("zh-CN", "Chinese (Simplified)")
    CHINESE_TRADITIONAL = ("zh-TW", "Chinese (Traditional)")
    ARABIC = ("ar", "Arabic")
    HINDI = ("hi", "Hindi")
    BENGALI = ("bn", "Bengali")
    TURKISH = ("tr", "Turkish")
    DUTCH = ("nl", "Dutch")
    GREEK = ("el", "Greek")
    POLISH = ("pl", "Polish")
    UKRAINIAN = ("uk", "Ukrainian")
    VIETNAMESE = ("vi", "Vietnamese")
    THAI = ("th", "Thai")
    
    @classmethod
    def get_code(cls, language: str) -> str:
        """Get language code from language name or code"""
        language = language.strip().lower()
        for lang in cls:
            if language in (lang.value[0].lower(), lang.value[1].lower()):
                return lang.value[0]
        raise ValueError(f"Unsupported language: {language}")
    
    @classmethod
    def get_display_name(cls, language_code: str) -> str:
        """Get display name from language code"""
        language_code = language_code.strip().lower()
        for lang in cls:
            if lang.value[0].lower() == language_code:
                return lang.value[1]
        return language_code

# Custom exceptions
class TranslationError(Exception):
    """Base exception for translation errors"""
    pass

class InvalidInputError(TranslationError):
    """Raised when input validation fails"""
    pass

class LanguageNotSupportedError(TranslationError):
    """Raised when a language is not supported"""
    pass

class TranslationAPIError(TranslationError):
    """Raised when there's an error with the translation API"""
    pass

# Initialize Gemini API
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set")
    
    genai.configure(api_key=api_key)
    
    # List available models and select the first available one
    available_models = list(genai.list_models())
    if not available_models:
        raise ValueError("No models available. Please check your API key and permissions.")
    
    # Try to find a suitable model
    model_name = None
    preferred_models = ['gemini-pro', 'models/gemini-pro']
    
    for m in available_models:
        if m.name in preferred_models:
            model_name = m.name
            break
    
    if not model_name and available_models:
        model_name = available_models[0].name
        logger.warning(f"Preferred models not found. Using first available model: {model_name}")
    
    if not model_name:
        raise ValueError("No suitable model found")
    
    model = genai.GenerativeModel(model_name)
    logger.info(f"Successfully initialized Gemini translation service with model: {model_name}")
    
except Exception as e:
    logger.error(f"Failed to initialize Gemini API: {str(e)}")
    logger.error("Available models:" + "\n".join([m.name for m in genai.list_models()]))
    raise

def retry_on_failure(max_retries: int = MAX_RETRIES):
    """Decorator to retry a function on failure with exponential backoff"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt == max_retries - 1:
                        break
                    
                    # Exponential backoff with jitter
                    delay = (INITIAL_RETRY_DELAY * (2 ** attempt) + 
                            random.uniform(0, 1))  # Add jitter
                    logger.warning(
                        f"Attempt {attempt + 1} failed. Retrying in {delay:.2f}s. Error: {str(e)}"
                    )
                    time.sleep(delay)
            
            logger.error(f"All {max_retries} attempts failed. Last error: {str(last_exception)}")
            raise last_exception
        return wrapper
    return decorator

def validate_text(text: str) -> None:
    """Validate input text"""
    if not text or not isinstance(text, str):
        raise InvalidInputError("Input text cannot be empty")
    
    if len(text.strip()) == 0:
        raise InvalidInputError("Input text cannot be empty or whitespace")
    
    if len(text) > MAX_TEXT_LENGTH:
        raise InvalidInputError(
            f"Text length ({len(text)}) exceeds maximum allowed length ({MAX_TEXT_LENGTH})"
        )

def detect_language(text: str) -> str:
    """Detect the language of the given text"""
    try:
        lang = detect(text)
        logger.debug(f"Detected language: {lang}")
        return lang
    except LangDetectException as e:
        logger.warning(f"Language detection failed: {str(e)}")
        return "unknown"

def get_supported_languages() -> List[Dict[str, str]]:
    """Get list of all supported languages"""
    return [{"code": lang.value[0], "name": lang.value[1]} for lang in Language]

def is_language_supported(language: str) -> bool:
    """Check if a language is supported"""
    try:
        Language.get_code(language)
        return True
    except ValueError:
        return False

def normalize_language(language: str) -> str:
    """Normalize language input to standard code"""
    try:
        return Language.get_code(language)
    except ValueError as e:
        raise LanguageNotSupportedError(str(e))

def build_translation_prompt(
    text: str, 
    target_language: str, 
    source_language: Optional[str] = None,
    preserve_formatting: bool = True,
    cultural_adaptation: bool = True
) -> str:
    """Build a detailed prompt for translation"""
    target_lang_name = Language.get_display_name(target_language)
    
    instructions = [
        f"Translate the following text to {target_lang_name} ({target_language}):"
    ]
    
    if source_language and source_language != "unknown":
        source_lang_name = Language.get_display_name(source_language)
        instructions.append(f"Source language: {source_lang_name} ({source_language})")
    
    if preserve_formatting:
        instructions.append("Preserve all formatting, including line breaks, lists, and special characters.")
    
    if cultural_adaptation:
        instructions.extend([
            "Adapt the translation to be culturally appropriate for the target language.",
            "Handle proper nouns, names, and culturally-specific references appropriately.",
            "Maintain the original tone and style of the text."
        ])
    
    instructions.extend([
        "\nText to translate:",
        f"```{text}```"
    ])
    
    return "\n".join(instructions)

@retry_on_failure()
def translate_text(
    text: str, 
    target_language: Union[str, Language],
    source_language: Optional[Union[str, Language]] = None,
    preserve_formatting: bool = True,
    cultural_adaptation: bool = True,
    temperature: float = DEFAULT_TEMPERATURE,
    max_output_tokens: int = MAX_OUTPUT_TOKENS
) -> str:
    """
    Translate text to the target language with enhanced error handling and features.
    
    Args:
        text: The text to translate
        target_language: Target language code or name (e.g., 'es' or 'Spanish')
        source_language: Source language code or name (optional, auto-detected if not provided)
        preserve_formatting: Whether to preserve formatting (default: True)
        cultural_adaptation: Whether to adapt culturally (default: True)
        temperature: Controls randomness (0.0 to 1.0)
        max_output_tokens: Maximum number of tokens in the response
        
    Returns:
        Translated text
        
    Raises:
        InvalidInputError: If input validation fails
        LanguageNotSupportedError: If language is not supported
        TranslationAPIError: If there's an error with the translation API
    """
    try:
        # Input validation
        validate_text(text)
        
        # Normalize language codes
        target_language = normalize_language(target_language)
        
        # Detect source language if not provided
        if not source_language:
            source_language = detect_language(text)
        else:
            source_language = normalize_language(source_language)
        
        # Skip translation if source and target languages are the same
        if source_language == target_language:
            logger.info("Source and target languages are the same. Returning original text.")
            return text
        
        # Build the translation prompt
        prompt = build_translation_prompt(
            text=text,
            target_language=target_language,
            source_language=source_language,
            preserve_formatting=preserve_formatting,
            cultural_adaptation=cultural_adaptation
        )
        
        # Call the Gemini API
        logger.info(f"Translating text from {source_language} to {target_language}")
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=max_output_tokens,
                temperature=temperature
            )
        )
        
        if not response or not response.text:
            raise TranslationAPIError("Empty response from translation API")
        
        translated_text = response.text.strip()
        
        # Basic validation of the translated text
        if not translated_text:
            raise TranslationAPIError("Received empty translation")
        
        logger.debug(f"Successfully translated text to {target_language}")
        return translated_text
        
    except LangDetectException as e:
        error_msg = f"Language detection failed: {str(e)}"
        logger.error(error_msg)
        raise TranslationError(error_msg) from e
    except Exception as e:
        error_msg = f"Translation failed: {str(e)}"
        logger.error(error_msg, exc_info=True)
        raise TranslationAPIError(error_msg) from e

def batch_translate(
    texts: List[str],
    target_language: Union[str, Language],
    source_language: Optional[Union[str, Language]] = None,
    **kwargs
) -> List[str]:
    """
    Translate multiple texts to the target language.
    
    Args:
        texts: List of texts to translate
        target_language: Target language code or name
        source_language: Source language code or name (optional)
        **kwargs: Additional arguments to pass to translate_text
        
    Returns:
        List of translated texts
    """
    if not isinstance(texts, list):
        raise InvalidInputError("Input must be a list of texts")
    
    return [
        translate_text(text, target_language, source_language, **kwargs)
        for text in texts
    ]

def test_translation():
    """Test function to verify the translation service is working"""
    test_cases = [
        ("Hello, how are you?", "es"),
        ("This is a test of the translation service.", "fr"),
        ("The quick brown fox jumps over the lazy dog.", "de"),
    ]
    
    for text, lang in test_cases:
        try:
            print(f"\nOriginal ({detect_language(text)}): {text}")
            translated = translate_text(text, lang)
            print(f"Translated ({lang}): {translated}")
        except Exception as e:
            print(f"Error translating '{text}' to {lang}: {str(e)}")

if __name__ == "__main__":
    test_translation()
