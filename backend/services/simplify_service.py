import logging
import re
from typing import Dict, Optional, Union, List
from enum import Enum
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from langdetect import detect, LangDetectException
from .translate_service import Language, TranslationError, InvalidInputError, TranslationAPIError

logger = logging.getLogger(__name__)

class SimplificationLevel(str, Enum):
    VERY_SIMPLE = "very-simple"  # For 5th grade level
    MODERATE = "moderate"        # For 8th grade level
    PROFESSIONAL = "professional" # For clear professional communication

class Tone(str, Enum):
    FRIENDLY = "friendly"
    FORMAL = "formal"
    ACADEMIC = "academic"

class OutputFormat(str, Enum):
    SIMPLIFIED = "simplified"
    SUMMARY = "summary"
    GLOSSARY = "glossary"
    KEYWORDS = "keywords"

class SimplificationError(Exception):
    """Base exception for simplification errors"""
    pass

def build_simplification_prompt(
    text: str,
    level: SimplificationLevel = SimplificationLevel.MODERATE,
    tone: Tone = Tone.FRIENDLY,
    output_format: OutputFormat = OutputFormat.SIMPLIFIED,
    target_language: Optional[str] = None
) -> str:
    """Build a prompt for text simplification.
    
    Args:
        text: The text to simplify
        level: The simplification level
        tone: The desired tone
        output_format: The output format
        target_language: Optional target language for translation
        
    Returns:
        A formatted prompt for the AI model
    """
    level_instructions = {
        SimplificationLevel.VERY_SIMPLE: (
            "Simplify this text for a 5th grade student. "
            "Use simple words, short sentences, and explain concepts clearly. "
            "Break down complex ideas into easy-to-understand parts."
        ),
        SimplificationLevel.MODERATE: (
            "Simplify this text for an 8th grade reading level. "
            "Use clear language and explain any technical terms. "
            "Keep sentences concise but complete."
        ),
        SimplificationLevel.PROFESSIONAL: (
            "Rephrase this text for clear professional communication. "
            "Remove jargon and simplify complex language while maintaining accuracy. "
            "Use active voice and be concise."
        )
    }
    
    tone_instructions = {
        Tone.FRIENDLY: "Use a warm, conversational tone.",
        Tone.FORMAL: "Use a professional, formal tone.",
        Tone.ACADEMIC: "Use a clear, academic tone suitable for educational content."
    }
    
    format_instructions = {
        OutputFormat.SIMPLIFIED: "Provide only the simplified text.",
        OutputFormat.SUMMARY: "Provide a concise summary of the key points.",
        OutputFormat.GLOSSARY: "Extract and define key terms with simple explanations.",
        OutputFormat.KEYWORDS: "Extract the most important keywords and phrases."
    }
    
    instructions = [
        level_instructions.get(level, level_instructions[SimplificationLevel.MODERATE]),
        tone_instructions.get(tone, tone_instructions[Tone.FRIENDLY]),
        format_instructions.get(output_format, format_instructions[OutputFormat.SIMPLIFIED])
    ]
    
    if target_language and target_language != "en":
        lang_name = Language.get_display_name(target_language)
        instructions.append(f"The output should be in {lang_name} ({target_language}).")
    
    instructions.extend([
        "",
        f"```{text}```"
    ])
    
    return "\n".join(instructions)

def chunk_text(
    text: str, 
    max_chunk_size: int = 8000,
    chunk_overlap: int = 200,
    min_chunk_size: int = 500
) -> List[str]:
    """
    Split text into chunks of approximately max_chunk_size characters,
    trying to break at sentence boundaries where possible.
    
    Args:
        text: The text to split into chunks
        max_chunk_size: Maximum size of each chunk in characters
        chunk_overlap: Number of characters to overlap between chunks
        min_chunk_size: Minimum size of a chunk (except possibly the last one)
        
    Returns:
        List of text chunks
    """
    if not text or not isinstance(text, str):
        return []
    
    # Normalize whitespace but preserve paragraph breaks
    text = re.sub(r'\s+', ' ', text.strip())
    
    # If text is smaller than max_chunk_size, return as is
    if len(text) <= max_chunk_size:
        return [text]
    
    # First try to split at paragraph breaks
    paragraphs = re.split(r'(?<=\n\s*\n)', text)
    
    # If paragraphs are too large, split at sentence boundaries
    if any(len(p) > max_chunk_size for p in paragraphs):
        # Split at sentence boundaries (followed by space and capital letter or number)
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])', text)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            # If adding this sentence would exceed max_chunk_size and we have content
            if (len(current_chunk) + len(sentence) > max_chunk_size and 
                len(current_chunk) >= min_chunk_size):
                chunks.append(current_chunk)
                # Start new chunk with overlap from previous
                overlap_start = max(0, len(current_chunk) - chunk_overlap)
                current_chunk = current_chunk[overlap_start:] + " " + sentence
            else:
                current_chunk = (current_chunk + " " + sentence).strip()
        
        if current_chunk:
            chunks.append(current_chunk)
            
        # If we still have chunks that are too large, split them by length
        final_chunks = []
        for chunk in chunks:
            if len(chunk) > max_chunk_size * 1.5:  # Only split if significantly over
                # Split at the nearest space to max_chunk_size
                while len(chunk) > max_chunk_size:
                    split_at = chunk.rfind(' ', 0, max_chunk_size)
                    if split_at == -1:  # No space found, force split
                        split_at = max_chunk_size
                    final_chunks.append(chunk[:split_at].strip())
                    chunk = chunk[split_at:].strip()
                if chunk:
                    final_chunks.append(chunk)
            else:
                final_chunks.append(chunk)
                
        return final_chunks
    
    # If we got here, paragraphs are a good size
    return [p.strip() for p in paragraphs if p.strip()]

class TextSimplifier:
    def __init__(self, model_name: str = "gemini-1.5-pro"):
        """Initialize the text simplifier with a Gemini model"""
        try:
            self.model = genai.GenerativeModel(model_name)
        except Exception as e:
            logger.warning(f"Failed to initialize Gemini model: {e}")
            self.model = None
    def simplify_text(
        self,
        text: str,
        level: Union[str, SimplificationLevel] = SimplificationLevel.MODERATE,
        tone: Union[str, Tone] = Tone.FRIENDLY,
        output_format: Union[str, OutputFormat] = OutputFormat.SIMPLIFIED,
        target_language: Optional[str] = None,
        max_output_tokens: int = 4000,  # Increased from 1000 to 4000
        temperature: float = 0.3,
        max_retries: int = 3,
        chunk_size: int = 10000,  # Increased chunk size to handle larger text
        chunk_overlap: int = 200  # Add overlap to maintain context between chunks
    ) -> Dict[str, any]:
        """
        Simplify text using the Gemini model with improved handling for large texts.
        
        Args:
            text: The text to simplify
            level: Simplification level (very-simple, moderate, professional)
            tone: Output tone (friendly, formal, academic)
            output_format: Output format (simplified, summary, glossary, keywords)
            target_language: Optional target language code (e.g., 'es', 'fr')
            max_output_tokens: Maximum tokens in the response (up to 4000)
            temperature: Controls randomness (0.0 to 1.0)
            max_retries: Maximum number of retry attempts
            chunk_size: Size of each text chunk for processing
            chunk_overlap: Number of characters to overlap between chunks
            
        Returns:
            A dictionary containing the simplified text and metadata
            
        Raises:
            InvalidInputError: If input validation fails
            SimplificationError: If simplification fails after retries
        """
        try:
            # Validate input
            if not text or not isinstance(text, str):
                raise InvalidInputError("Input text cannot be empty")
                
            if len(text.strip()) == 0:
                raise InvalidInputError("Input text cannot be empty or whitespace")
            
            # Convert string enums if needed
            if isinstance(level, str):
                level = SimplificationLevel(level.lower())
            if isinstance(tone, str):
                tone = Tone(tone.lower())
            if isinstance(output_format, str):
                output_format = OutputFormat(output_format.lower())
            
            # Clean and normalize the input text
            text = ' '.join(text.split())
            
            # Process in chunks if text is large
            if len(text) > chunk_size:
                logger.info(f"Processing large text in chunks (total length: {len(text)} chars)")
                chunks = []
                for i in range(0, len(text), chunk_size - chunk_overlap):
                    start = max(0, i - chunk_overlap if i > 0 else 0)
                    end = min(len(text), i + chunk_size)
                    chunks.append(text[start:end])
                logger.info(f"Split text into {len(chunks)} chunks for processing")
            else:
                chunks = [text]
            
            simplified_chunks = []
            
            for i, chunk in enumerate(chunks):
                logger.info(f"Processing chunk {i+1}/{len(chunks)} ({len(chunk)} characters)")
                
                prompt = build_simplification_prompt(
                    text=chunk,
                    level=level,
                    tone=tone,
                    output_format=output_format,
                    target_language=target_language
                )
                
                # Check if model is available
                if not self.model:
                    raise SimplificationError("Gemini model not available")
                
                # Generate response with retries
                for attempt in range(max_retries):
                    try:
                        response = self.model.generate_content(
                            prompt,
                            generation_config=GenerationConfig(
                                max_output_tokens=min(max_output_tokens, 4000),
                                temperature=temperature
                            )
                        )
                        
                        if not response or not response.text:
                            raise SimplificationError("Empty response from API")
                            
                        simplified_chunks.append(response.text.strip())
                        break
                        
                    except Exception as e:
                        if attempt == max_retries - 1:
                            raise SimplificationError(f"Failed to simplify text after {max_retries} attempts: {str(e)}")
                        continue
            
            # Combine chunks with proper spacing
            simplified_text = "\n\n".join(simplified_chunks).strip()
            
            return {
                'result': simplified_text,
                'status': 'success',
                'chunks_processed': len(chunks),
                'level': level.value,
                'tone': tone.value,
                'format': output_format.value,
                'target_language': target_language or 'en'
            }
            
        except Exception as e:
            error_msg = f"Simplification failed: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            if isinstance(e, (InvalidInputError, SimplificationError)):
                raise
                
            raise SimplificationError(error_msg) from e

# Create a default instance for convenience
try:
    simplifier = TextSimplifier()
except Exception as e:
    logger.warning(f"Failed to create default simplifier: {e}")
    simplifier = None

def simplify_text(
    text: str,
    level: str = "moderate",
    tone: str = "friendly",
    output_format: str = "simplified",
    target_language: Optional[str] = None,
    **kwargs
) -> Dict[str, any]:
    """
    Simplified interface for text simplification.
    
    Args:
        text: The text to simplify
        level: Simplification level (very-simple, moderate, professional)
        tone: Output tone (friendly, formal, academic)
        output_format: Output format (simplified, summary, glossary, keywords)
        target_language: Optional target language code (e.g., 'es', 'fr')
        **kwargs: Additional arguments to pass to TextSimplifier.simplify_text
        
    Returns:
        A dictionary containing the simplified text and metadata
    """
    if not simplifier:
        raise SimplificationError("Text simplifier not available")
        
    return simplifier.simplify_text(
        text=text,
        level=level,
        tone=tone,
        output_format=output_format,
        target_language=target_language,
        **kwargs
    )

# Example usage
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Example text to simplify
    sample_text = """
    The concept of artificial intelligence dates back to antiquity with myths, stories and rumors of artificial beings endowed with intelligence or consciousness by master craftsmen. The seeds of modern AI were planted by classical philosophers who attempted to describe the process of human thinking as the mechanical manipulation of symbols. This work culminated in the invention of the programmable digital computer in the 1940s, a machine based on the abstract essence of mathematical reasoning. This device and the ideas behind it inspired a handful of scientists to begin seriously discussing the possibility of building an electronic brain.
    """
    
    try:
        # Simple usage
        result = simplify_text(
            text=sample_text,
            level="moderate",
            tone="friendly",
            output_format="simplified"
        )
        
        print("\nOriginal text:")
        print("-" * 50)
        print(sample_text)
        print("\nSimplified text:")
        print("-" * 50)
        print(result['result'])
        
    except Exception as e:
        print(f"Error: {str(e)}")
