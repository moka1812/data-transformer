from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from app.exceptions import AuthenticationError

# Security scheme for API key authentication - auto_error=False to handle errors ourselves
security = HTTPBearer(auto_error=False)


def get_api_key():
    """Get API key from environment variable dynamically"""
    return os.getenv("API_KEY", "your-secret-api-key-here")


def verify_api_key(
    request: Request, credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Verify the API key from the Authorization header.
    Expected format: Bearer your-api-key-here
    """
    # Get API key dynamically
    api_key = get_api_key()

    # Check if Authorization header is missing
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise AuthenticationError("Missing Authorization header")

    # Check if Authorization header has correct format
    if not auth_header.startswith("Bearer "):
        raise AuthenticationError(
            "Invalid Authorization header format. Use 'Bearer <token>'"
        )

    # Check if credentials were parsed correctly
    if not credentials:
        raise AuthenticationError(
            "Invalid Authorization header format. Use 'Bearer <token>'"
        )

    # Check if the API key is valid
    if credentials.credentials != api_key:
        raise AuthenticationError("Invalid API key")

    return credentials.credentials


def require_auth():
    """
    Authentication dependency that doesn't return anything.
    Use this when you only need authentication, not the API key value.
    """

    def _auth_dependency(
        request: Request, credentials: HTTPAuthorizationCredentials = Depends(security)
    ):
        # Get API key dynamically
        api_key = get_api_key()

        # Check if Authorization header is missing
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            raise AuthenticationError("Missing Authorization header")

        # Check if Authorization header has correct format
        if not auth_header.startswith("Bearer "):
            raise AuthenticationError(
                "Invalid Authorization header format. Use 'Bearer <token>'"
            )

        # Check if credentials were parsed correctly
        if not credentials:
            raise AuthenticationError(
                "Invalid Authorization header format. Use 'Bearer <token>'"
            )

        # Check if the API key is valid
        if credentials.credentials != api_key:
            raise AuthenticationError("Invalid API key")

        # Return None since we don't need the API key value
        return None

    return Depends(_auth_dependency)
