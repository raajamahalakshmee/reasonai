from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.openrouter_service import adjust_style

router = APIRouter(prefix="/api")

class StyleRequest(BaseModel):
    text: str
    style_type: str
    language: str = "en"

@router.post("/style")
def style_text_endpoint(request: StyleRequest):
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        result = adjust_style(request.text, request.style_type, request.language)
        return {"result": result, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
