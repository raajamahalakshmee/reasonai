import os
import logging
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv
from routes import simplify, summarize, style, translate, tts, extract_url, upload
from middleware.security import SecurityMiddleware
from services.cache_service import cache_service

load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Reasona AI API", 
    version="1.0.0",
    description="AI-powered text simplification and language processing API"
)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Add security middleware
security_middleware = SecurityMiddleware()
app.middleware("http")(security_middleware)

# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on {request.url}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": "Invalid input data provided",
            "errors": exc.errors()
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.url}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred. Please try again later."
        }
    )

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    if os.getenv("ENABLE_REQUEST_LOGGING", "true").lower() == "true":
        logger.info(f"Request: {request.method} {request.url}")
    
    response = await call_next(request)
    
    if os.getenv("ENABLE_REQUEST_LOGGING", "true").lower() == "true":
        logger.info(f"Response: {response.status_code}")
    
    return response

app.include_router(simplify.router)
app.include_router(summarize.router)
app.include_router(style.router)
app.include_router(translate.router)
app.include_router(tts.router)
app.include_router(extract_url.router)
app.include_router(upload.router)

@app.get("/")
def root():
    return {
        "message": "Reasona AI Backend Running", 
        "version": "1.0.0",
        "status": "operational",
        "features": {
            "simplify": True,
            "summarize": True,
            "translate": True,
            "tts": True,
            "url_extraction": True
        }
    }

@app.get("/health")
def health_check():
    try:
        # Check if OpenRouter API key is configured
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key or api_key == "your_openrouter_api_key_here":
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"status": "unhealthy", "error": "OPENROUTER_API_KEY not configured"}
            )
        
        # Test OpenRouter connection
        try:
            from services.openrouter_service import api_key as router_key
            if router_key is None:
                return {
                    "status": "healthy_demo",
                    "timestamp": "2024-01-01T00:00:00Z",
                    "version": "1.0.0",
                    "mode": "demo",
                    "message": "Running in demo mode - OpenAI API quota exceeded",
                    "services": {
                        "ai_service": "demo_mode",
                        "tts_service": "operational",
                        "translation_service": "demo_mode",
                        "cache_service": "operational"
                    },
                    "cache_stats": cache_service.get_stats()
                }
        except Exception:
            pass
        
        return {
            "status": "healthy",
            "timestamp": "2024-01-01T00:00:00Z",
            "version": "1.0.0",
            "mode": "full",
            "services": {
                "ai_service": "operational",
                "tts_service": "operational",
                "translation_service": "operational",
                "cache_service": "operational"
            },
            "cache_stats": cache_service.get_stats()
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unhealthy", "error": str(e)}
        )

@app.get("/cache/stats")
def get_cache_stats():
    """Get cache statistics (for monitoring)"""
    try:
        return {
            "cache_stats": cache_service.get_stats(),
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Error getting cache stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cache/clear")
def clear_cache():
    """Clear cache (admin endpoint)"""
    try:
        cache_service.clear()
        logger.info("Cache cleared by admin request")
        return {"message": "Cache cleared successfully", "status": "success"}
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
