from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.openrouter_service import summarize_text

router = APIRouter(prefix="/api")

class SummarizeRequest(BaseModel):
    text: str
    language: str = "en"

@router.post("/summarize")
def summarize(request: SummarizeRequest):
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        result = summarize_text(request.text, request.language)
        return {"result": result, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
