"""Health check endpoint tests."""

import pytest


@pytest.mark.unit
def test_root_endpoint(client):
    """Test root endpoint returns API info."""
    response = client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert data["app"] == "Email Automation Platform"
    assert "version" in data
    assert "environment" in data
    assert data["docs_url"] == "/docs"
    assert data["health_url"] == "/health"


@pytest.mark.unit
def test_health_check_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert "checks" in data
    assert "api" in data["checks"]


@pytest.mark.unit
def test_readiness_check_endpoint(client):
    """Test readiness check endpoint."""
    response = client.get("/health/ready")
    assert response.status_code in [200, 503]  # 200 if ready, 503 if not
    
    data = response.json()
    assert "ready" in data
