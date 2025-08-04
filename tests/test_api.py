import json

import pytest
import pandas as pd
from app.utils import validate_column_exists
from app.exceptions import InvalidPipelineFormat


def test_transform_endpoint(client, auth_headers):
    # Prepare a sample CSV
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\nBob,Manager,Sales,SalesCorp\nCharlie,Engineer,Tech,TechCorp\n"
    pipeline = {
        "steps": [
            {"name": "filter", "config": {"column": "role", "value": "Engineer"}},
            {"name": "rename", "config": {"old": "name", "new": "full_name"}},
            {"name": "uppercase", "config": {"column": "full_name"}},
        ]
    }
    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 2
    assert data[0]["full_name"] == "ALICE"
    assert data[1]["full_name"] == "CHARLIE"


def test_transform_with_invalid_csv(client, auth_headers):
    # Test with non-CSV file
    response = client.post(
        "/transform",
        files={"file": ("test.txt", "not a csv", "text/plain")},
        data={"pipeline": '{"steps": []}'},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Invalid CSV file" in response.json()["error"]


def test_transform_with_invalid_pipeline(client, auth_headers):
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\n"
    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": "invalid json"},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Invalid pipeline format" in response.json()["error"]


def test_transform_with_unknown_transformation(client, auth_headers):
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\n"
    pipeline = {"steps": [{"name": "unknown_transform", "config": {}}]}
    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Unknown transformation: unknown_transform" in response.json()["error"]


def test_enable_transformation(client, auth_headers):
    response = client.post(
        "/transform/enable/filter",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "filter"
    assert data["enabled"] is True


def test_disable_transformation(client, auth_headers):
    response = client.post(
        "/transform/disable/filter",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "filter"
    assert data["enabled"] is False


def test_transformation_status(client, auth_headers):
    # First enable it
    client.post(
        "/transform/enable/uppercase",
        headers=auth_headers,
    )

    response = client.get(
        "/transform/status/uppercase",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "uppercase"
    assert data["enabled"] is True


def test_enable_unknown_transformation(client, auth_headers):
    response = client.post(
        "/transform/enable/unknown_transform",
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Unknown transformation: unknown_transform" in response.json()["error"]


def test_disable_unknown_transformation(client, auth_headers):
    response = client.post(
        "/transform/disable/unknown_transform",
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Unknown transformation: unknown_transform" in response.json()["error"]


def test_status_unknown_transformation(client, auth_headers):
    response = client.get(
        "/transform/status/unknown_transform",
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Unknown transformation: unknown_transform" in response.json()["error"]


def test_transform_with_disabled_transformation(client, auth_headers):
    # First disable the filter transformation
    disable_response = client.post(
        "/transform/disable/filter",
        headers=auth_headers,
    )
    assert disable_response.status_code == 200  # Verify disable worked

    # Verify it's actually disabled
    status_response = client.get(
        "/transform/status/filter",
        headers=auth_headers,
    )
    assert status_response.status_code == 200
    assert status_response.json()["enabled"] is False

    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\nBob,Manager,Sales,SalesCorp\n"
    pipeline = {
        "steps": [{"name": "filter", "config": {"column": "role", "value": "Engineer"}}]
    }

    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Transformation 'filter' is disabled" in response.json()["error"]


def test_lowercase_transformation(client, auth_headers):
    # Test the lowercase transformation in API
    csv_content = "name,role,department,company\nALICE,Engineer,Tech,TechCorp\nBOB,Manager,Sales,SalesCorp\n"
    pipeline = {"steps": [{"name": "lowercase", "config": {"column": "name"}}]}

    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 2
    assert data[0]["name"] == "alice"
    assert data[1]["name"] == "bob"


def test_enable_lowercase_transformation(client, auth_headers):
    response = client.post(
        "/transform/enable/lowercase",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "lowercase"
    assert data["enabled"] is True


def test_disable_lowercase_transformation(client, auth_headers):
    response = client.post(
        "/transform/disable/lowercase",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "lowercase"
    assert data["enabled"] is False


def test_lowercase_status(client, auth_headers):
    # First enable it
    client.post(
        "/transform/enable/lowercase",
        headers=auth_headers,
    )

    response = client.get(
        "/transform/status/lowercase",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "lowercase"
    assert data["enabled"] is True


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Hello, FastAPI!"


# Authentication Tests
def test_health_endpoint_no_auth(client):
    """Test that health endpoint doesn't require authentication"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_transform_endpoint_without_auth(client):
    """Test that transform endpoint requires authentication"""
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\n"
    pipeline = {"steps": []}

    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
    )
    assert response.status_code == 401
    assert "Authentication error" in response.json()["error"]


def test_transform_endpoint_with_invalid_auth_header(client):
    """Test transform endpoint with invalid auth header format"""
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\n"
    pipeline = {"steps": []}

    response = client.post(
        "/transform",
        headers={"Authorization": "InvalidFormat"},
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
    )
    assert response.status_code == 401
    assert "Invalid Authorization header format" in response.json()["error"]


def test_transform_endpoint_with_wrong_api_key(client, invalid_auth_headers):
    """Test transform endpoint with wrong API key"""
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\n"
    pipeline = {"steps": []}

    response = client.post(
        "/transform",
        headers=invalid_auth_headers,
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
    )
    assert response.status_code == 401
    assert "Invalid API key" in response.json()["error"]


def test_transform_endpoint_with_correct_auth(client, auth_headers):
    """Test transform endpoint with correct authentication"""
    csv_content = "name,role,department,company\nAlice,Engineer,Tech,TechCorp\n"
    pipeline = {"steps": []}

    response = client.post(
        "/transform",
        headers=auth_headers,
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
    )
    assert response.status_code == 200


def test_enable_transform_without_auth(client):
    """Test enable endpoint requires authentication"""
    response = client.post("/transform/enable/filter")
    assert response.status_code == 401
    assert "Authentication error" in response.json()["error"]


def test_enable_transform_with_auth(client, auth_headers):
    """Test enable endpoint with correct authentication"""
    response = client.post(
        "/transform/enable/filter",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "filter"
    assert response.json()["enabled"] is True


def test_disable_transform_without_auth(client):
    """Test disable endpoint requires authentication"""
    response = client.post("/transform/disable/filter")
    assert response.status_code == 401
    assert "Authentication error" in response.json()["error"]


def test_disable_transform_with_auth(client, auth_headers):
    """Test disable endpoint with correct authentication"""
    response = client.post(
        "/transform/disable/filter",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "filter"
    assert response.json()["enabled"] is False


def test_status_transform_without_auth(client):
    """Test status endpoint requires authentication"""
    response = client.get("/transform/status/filter")
    assert response.status_code == 401
    assert "Authentication error" in response.json()["error"]


def test_status_transform_with_auth(client, auth_headers):
    """Test status endpoint with correct authentication"""
    # First enable the transformation
    client.post(
        "/transform/enable/filter",
        headers=auth_headers,
    )

    response = client.get(
        "/transform/status/filter",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "filter"
    assert response.json()["enabled"] is True


def test_rate_limiting_disabled_in_tests(client, auth_headers):
    """Test that rate limiting is disabled during tests"""
    from app.rate_limit import rate_limiter

    # Make multiple requests to the same endpoint
    for i in range(20):  # More than the 10/minute limit
        response = client.post(
            "/transform",
            files={"file": ("test.csv", "name,role\nAlice,Engineer", "text/csv")},
            data={"pipeline": '{"steps": []}'},
            headers=auth_headers,
        )
        # All requests should succeed because rate limiting is disabled
        assert response.status_code in [200, 400]  # 400 is expected for empty pipeline


def test_transform_with_missing_column(client, auth_headers):
    # CSV does not have a 'missing_col' column
    csv_content = "name,role\nAlice,Engineer\nBob,Manager\n"
    pipeline = {
        "steps": [
            {
                "name": "filter",
                "config": {"column": "missing_col", "value": "something"},
            }
        ]
    }
    response = client.post(
        "/transform",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"pipeline": json.dumps(pipeline)},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "does not exist" in response.json()["error"]
