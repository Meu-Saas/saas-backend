import time
import logging
from collections import defaultdict
from typing import Dict, Tuple
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from ..config import settings

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.requests: Dict[str, list] = defaultdict(list)
        self.auth_requests: Dict[str, list] = defaultdict(list)
    
    def _get_client_id(self, request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
    
    def _is_rate_limited(
        self, 
        client_id: str, 
        requests_dict: Dict[str, list],
        limit: int,
        window: int = 60
    ) -> Tuple[bool, int]:
        now = time.time()
        window_start = now - window
        
        requests_dict[client_id] = [
            ts for ts in requests_dict[client_id] 
            if ts > window_start
        ]
        
        current_count = len(requests_dict[client_id])
        
        if current_count >= limit:
            retry_after = int(requests_dict[client_id][0] - window_start) + 1
            return True, retry_after
        
        requests_dict[client_id].append(now)
        return False, 0
    
    async def dispatch(self, request: Request, call_next):
        client_id = self._get_client_id(request)
        path = request.url.path
        
        is_auth_endpoint = path.startswith("/api/v1/auth") or path.startswith("/auth")
        
        if is_auth_endpoint:
            is_limited, retry_after = self._is_rate_limited(
                client_id,
                self.auth_requests,
                settings.AUTH_RATE_LIMIT_PER_MINUTE
            )
        else:
            is_limited, retry_after = self._is_rate_limited(
                client_id,
                self.requests,
                settings.RATE_LIMIT_PER_MINUTE
            )
        
        if is_limited:
            logger.warning(
                f"Rate limit exceeded for {client_id} on {path}",
                extra={
                    "client_id": client_id,
                    "path": path,
                    "retry_after": retry_after
                }
            )
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Too many requests. Please try again later.",
                    "retry_after": retry_after
                },
                headers={"Retry-After": str(retry_after)}
            )
        
        return await call_next(request)
