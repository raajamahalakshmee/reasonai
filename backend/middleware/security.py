import os
import time
from typing import Dict
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

# Rate limiting storage (in production, use Redis)
rate_limit_storage: Dict[str, list] = {}

class SecurityMiddleware:
    def __init__(self):
        self.api_secret = os.getenv("API_SECRET_KEY")
        self.rate_limit_per_minute = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
        self.enable_api_key = os.getenv("ENABLE_API_KEY_AUTH", "false").lower() == "true"

    async def __call__(self, request: Request, call_next):
        # Skip security for health checks and root endpoint
        if request.url.path in ["/", "/health", "/docs", "/openapi.json"]:
            return await call_next(request)

        # Rate limiting
        if not self._check_rate_limit(request):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Rate limit exceeded",
                    "detail": f"Maximum {self.rate_limit_per_minute} requests per minute allowed"
                }
            )

        # API key authentication (if enabled)
        if self.enable_api_key and not self._check_api_key(request):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "Unauthorized",
                    "detail": "Valid API key required"
                }
            )

        # Security headers
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response

    def _check_rate_limit(self, request: Request) -> bool:
        """Check if request is within rate limit"""
        client_ip = self._get_client_ip(request)
        current_time = time.time()
        
        # Clean old entries (older than 1 minute)
        if client_ip in rate_limit_storage:
            rate_limit_storage[client_ip] = [
                timestamp for timestamp in rate_limit_storage[client_ip]
                if current_time - timestamp < 60
            ]
        else:
            rate_limit_storage[client_ip] = []

        # Check if limit exceeded
        if len(rate_limit_storage[client_ip]) >= self.rate_limit_per_minute:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return False

        # Add current request
        rate_limit_storage[client_ip].append(current_time)
        return True

    def _check_api_key(self, request: Request) -> bool:
        """Check if request has valid API key"""
        if not self.api_secret:
            return True  # No API key configured, allow all requests

        api_key = request.headers.get("X-API-Key")
        return api_key == self.api_secret

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        # Check for forwarded IP first (for reverse proxies)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        # Check for real IP header
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback to direct client IP
        return request.client.host if request.client else "unknown"

# Input sanitization
def sanitize_text(text: str) -> str:
    """Basic text sanitization"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '&']
    for char in dangerous_chars:
        text = text.replace(char, '')
    
    # Limit length
    if len(text) > 100000:  # 100k character limit
        text = text[:100000]
    
    return text.strip()

def validate_content_type(content_type: str) -> bool:
    """Validate content type for file uploads"""
    allowed_types = [
        'text/plain',
        'text/html',
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ]
    
    return content_type in allowed_types
