from fastapi import Request, HTTPException, status
from datetime import datetime, timedelta
from collections import defaultdict
import time
import os


# Simple in-memory rate limiter
class SimpleRateLimiter:
    def __init__(self):
        self.requests = defaultdict(list)
        self.disabled = os.getenv("DISABLE_RATE_LIMIT", "false").lower() == "true"

    def is_allowed(self, key: str, limit: int, window: int) -> bool:
        """Check if request is allowed based on rate limit"""
        # Skip rate limiting if disabled (for tests)
        if self.disabled:
            return True

        now = time.time()
        # Clean old requests outside the window
        self.requests[key] = [
            req_time for req_time in self.requests[key] if now - req_time < window
        ]

        # Check if under limit
        if len(self.requests[key]) < limit:
            self.requests[key].append(now)
            return True
        return False

    def reset(self):
        """Reset all rate limiting data (useful for tests)"""
        self.requests.clear()


# Global rate limiter instance
rate_limiter = SimpleRateLimiter()


def rate_limit(limit: str):
    """
    Dependency for rate limiting endpoints.

    Args:
        limit: Rate limit string (e.g., "5/minute", "100/hour", "1000/day")
    """

    def parse_limit(limit_str: str):
        """Parse limit string like '5/minute'"""
        parts = limit_str.split('/')
        if len(parts) != 2:
            raise ValueError(f"Invalid limit format: {limit_str}")

        count = int(parts[0])
        unit = parts[1]

        if unit == "minute":
            window = 60
        elif unit == "hour":
            window = 3600
        elif unit == "day":
            window = 86400
        else:
            raise ValueError(f"Unsupported time unit: {unit}")

        return count, window

    def rate_limit_dependency(request: Request):
        # Get client IP
        client_ip = request.client.host

        # Parse limit
        count, window = parse_limit(limit)

        # Check rate limit
        if not rate_limiter.is_allowed(client_ip, count, window):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {limit}",
            )
        return True

    return rate_limit_dependency


def setup_rate_limiting(app):
    """Setup rate limiting for the FastAPI app"""
    # No setup needed for simple rate limiter
    pass


def disable_rate_limiting():
    """Disable rate limiting (for tests)"""
    rate_limiter.disabled = True


def enable_rate_limiting():
    """Enable rate limiting"""
    rate_limiter.disabled = False


def reset_rate_limiting():
    """Reset rate limiting data (for tests)"""
    rate_limiter.reset()
