import os
import pytest
from fastapi.testclient import TestClient
from app.redis import get_redis
from tests.utils import MockRedis
from app.rate_limit import disable_rate_limiting, reset_rate_limiting

# Test configuration
TEST_API_KEY = "test-api-key-12345"

# Set environment variables before importing app
os.environ["API_KEY"] = TEST_API_KEY
os.environ["DISABLE_RATE_LIMIT"] = "true"

# Import app after setting environment variables
from app.main import app


@pytest.fixture(autouse=True)
def override_redis_dependency():
    """Override Redis dependency with mock for all tests"""
    # Create a single MockRedis instance that persists for the test
    mock_redis_instance = MockRedis()

    async def _mock_redis():
        yield mock_redis_instance

    app.dependency_overrides[get_redis] = _mock_redis

    # Disable rate limiting for tests
    disable_rate_limiting()

    yield

    # Clean up
    app.dependency_overrides.clear()
    reset_rate_limiting()


@pytest.fixture
def client():
    """Test client with proper configuration"""
    return TestClient(app)


@pytest.fixture
def auth_headers():
    """Authentication headers for tests"""
    return {"Authorization": f"Bearer {TEST_API_KEY}"}


@pytest.fixture
def invalid_auth_headers():
    """Invalid authentication headers for tests"""
    return {"Authorization": "Bearer invalid-api-key"}
