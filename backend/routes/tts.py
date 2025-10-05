from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.tts_service import text_to_speech

router = APIRouter(prefix="/api")

class TTSRequest(BaseModel):
    text: str
    language: str = "en"

@router.post("/tts")
def generate_speech(request: TTSRequest):
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        return text_to_speech(request.text, request.language)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))