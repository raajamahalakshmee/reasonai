from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator
from services.openrouter_service import simplify_text
from typing import Optional
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Validation constants
ALLOWED_LEVELS = ['very-simple', 'moderate', 'professional']
ALLOWED_TONES = ['friendly', 'formal', 'academic']
ALLOWED_FORMATS = ['simplified', 'summary', 'glossary', 'keywords']
ALLOWED_LANGUAGES = ['en', 'es', 'fr', 'hi', 'ta']

def _validate_choice(value: str, allowed_values: list, field_name: str) -> str:
    if value not in allowed_values:
        raise ValueError(f'{field_name} must be one of: {", ".join(allowed_values)}')
    return value

class SimplifyRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50000, description="Text to simplify")
    style: str = Field("simple", description="Style of simplification")
    language: str = Field("en", description="Language code")
    simplificationLevel: str = Field("moderate", description="Level of simplification")
    tone: str = Field("friendly", description="Tone of the output")
    outputFormat: str = Field("simplified", description="Format of the output")

    @validator('text')
    def validate_text(cls, v):
        if not v or not v.strip():
            raise ValueError('Text cannot be empty')
        if len(v.strip()) < 3:
            raise ValueError('Text must be at least 3 characters long')
        return v.strip()

    @validator('simplificationLevel')
    def validate_simplification_level(cls, v):
        return _validate_choice(v, ALLOWED_LEVELS, 'Simplification level')

    @validator('tone')
    def validate_tone(cls, v):
        return _validate_choice(v, ALLOWED_TONES, 'Tone')

    @validator('outputFormat')
    def validate_output_format(cls, v):
        return _validate_choice(v, ALLOWED_FORMATS, 'Output format')

    @validator('language')
    def validate_language(cls, v):
        return _validate_choice(v, ALLOWED_LANGUAGES, 'Language')

@router.post("/simplify")
def simplify(request: SimplifyRequest):
    try:
        logger.info(f"Received simplify request for text of length {len(request.text)}")
        
        result = simplify_text(
            text=request.text,
            level=request.simplificationLevel,
            tone=request.tone,
            output_format=request.outputFormat,
            target_language=request.language if request.language != 'en' else None
        )
        
        logger.info("Simplify request completed successfully")
        
        # Ensure consistent response format
        if isinstance(result, dict):
            return {
                "result": result.get('result', ''),
                "status": "success",
                "glossary": result.get('glossary', {}),
                "keywords": result.get('keywords', []),
                "summary": result.get('summary', ''),
                "mode": result.get('mode', 'unknown')
            }
        else:
            return {
                "result": str(result),
                "status": "success",
                "glossary": {},
                "keywords": [],
                "summary": "",
                "mode": "fallback"
            }
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except TimeoutError as e:
        logger.error(f"AI service timeout: {str(e)}")
        raise HTTPException(status_code=504, detail="Request timeout - please try again")
    except ConnectionError as e:
        logger.error(f"AI service connection error: {str(e)}")
        raise HTTPException(status_code=503, detail="Service temporarily unavailable")
    except Exception as e:
        logger.error(f"Error in simplify endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
