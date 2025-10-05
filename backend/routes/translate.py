from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.openrouter_service import translate_text

router = APIRouter()

class TranslateRequest(BaseModel):
    text: str
    targetLanguage: str

class TranslateResponse(BaseModel):
    result: str

@router.post("/translate")
def translate_endpoint(request: TranslateRequest):
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        result = translate_text(request.text, request.targetLanguage)
        return {"result": result, "status": "success"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))