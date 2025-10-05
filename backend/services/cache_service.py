import hashlib
import json
import time
from typing import Any, Optional, Dict
import logging

logger = logging.getLogger(__name__)

# Simple in-memory cache (in production, use Redis)
_cache: Dict[str, Dict[str, Any]] = {}
CACHE_TTL = 3600  # 1 hour in seconds
MAX_CACHE_SIZE = 1000  # Maximum number of cached items

class CacheService:
    def __init__(self, ttl: int = CACHE_TTL, max_size: int = MAX_CACHE_SIZE):
        self.ttl = ttl
        self.max_size = max_size

    def _generate_key(self, text: str, **kwargs) -> str:
        """Generate a cache key from text and parameters"""
        # Create a hash of the text and parameters
        content = f"{text}:{json.dumps(kwargs, sort_keys=True)}"
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, text: str, **kwargs) -> Optional[Any]:
        """Get cached result for text and parameters"""
        key = self._generate_key(text, **kwargs)
        
        if key in _cache:
            cached_item = _cache[key]
            
            # Check if cache entry is still valid
            if time.time() - cached_item['timestamp'] < self.ttl:
                logger.info(f"Cache hit for key: {key[:8]}...")
                return cached_item['data']
            else:
                # Remove expired entry
                del _cache[key]
                logger.info(f"Cache expired for key: {key[:8]}...")
        
        return None

    def set(self, text: str, data: Any, **kwargs) -> None:
        """Cache result for text and parameters"""
        key = self._generate_key(text, **kwargs)
        
        # Check cache size and remove oldest entries if necessary
        if len(_cache) >= self.max_size:
            self._cleanup_old_entries()
        
        _cache[key] = {
            'data': data,
            'timestamp': time.time()
        }
        
        logger.info(f"Cached result for key: {key[:8]}...")

    def _cleanup_old_entries(self) -> None:
        """Remove oldest cache entries to make room"""
        if not _cache:
            return
        
        # Sort by timestamp and remove oldest 10%
        sorted_items = sorted(_cache.items(), key=lambda x: x[1]['timestamp'])
        items_to_remove = max(1, len(sorted_items) // 10)
        
        for key, _ in sorted_items[:items_to_remove]:
            del _cache[key]
        
        logger.info(f"Cleaned up {items_to_remove} old cache entries")

    def clear(self) -> None:
        """Clear all cache entries"""
        global _cache
        _cache.clear()
        logger.info("Cache cleared")

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        current_time = time.time()
        valid_entries = sum(
            1 for item in _cache.values() 
            if current_time - item['timestamp'] < self.ttl
        )
        
        return {
            'total_entries': len(_cache),
            'valid_entries': valid_entries,
            'expired_entries': len(_cache) - valid_entries,
            'cache_size_mb': sum(
                len(json.dumps(item['data']).encode()) 
                for item in _cache.values()
            ) / (1024 * 1024),
            'ttl_seconds': self.ttl
        }

# Global cache instance
cache_service = CacheService()
