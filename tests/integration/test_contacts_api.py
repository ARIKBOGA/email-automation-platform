"""Integration tests for Contact API endpoints."""

import pytest
from uuid import uuid4
from fastapi.testclient import TestClient

from src.main import app
from src.modules.contacts.domain.models import Contact


@pytest.mark.integration
class TestContactsAPI:
    """Test Contact API endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture
    def tenant_id(self):
        """Create test tenant ID."""
        return str(uuid4())

    async def test_create_contact(self, client, tenant_id):
        """Test creating a new contact."""
        payload = {
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "company_name": "Acme Corp",
            "job_title": "CTO",
            "country_code": "DE",
            "tenant_id": tenant_id,
        }
        
        response = client.post("/api/v1/contacts", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == payload["email"]
        assert data["first_name"] == payload["first_name"]
        assert data["tenant_id"] == tenant_id
        assert "id" in data
        assert "created_at" in data

    async def test_create_contact_duplicate_email(self, client, tenant_id):
        """Test creating contact with duplicate email fails."""
        payload = {
            "email": "john@example.com",
            "first_name": "John",
            "tenant_id": tenant_id,
        }
        
        # Create first contact
        response1 = client.post("/api/v1/contacts", json=payload)
        assert response1.status_code == 201
        
        # Try to create duplicate
        response2 = client.post("/api/v1/contacts", json=payload)
        assert response2.status_code == 400
        assert "Duplicate" in response2.json()["detail"]

    async def test_get_contact(self, client, tenant_id):
        """Test retrieving a contact."""
        # Create contact
        payload = {
            "email": "jane@example.com",
            "first_name": "Jane",
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/contacts", json=payload)
        contact_id = create_response.json()["id"]
        
        # Get contact
        response = client.get(f"/api/v1/contacts/{contact_id}", params={"tenant_id": tenant_id})
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == contact_id
        assert data["email"] == payload["email"]

    async def test_get_contact_not_found(self, client, tenant_id):
        """Test getting non-existent contact returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/contacts/{fake_id}", params={"tenant_id": tenant_id})
        
        assert response.status_code == 404

    async def test_list_contacts(self, client, tenant_id):
        """Test listing contacts."""
        # Create multiple contacts
        for i in range(3):
            payload = {
                "email": f"user{i}@example.com",
                "first_name": f"User{i}",
                "tenant_id": tenant_id,
            }
            client.post("/api/v1/contacts", json=payload)
        
        # List contacts
        response = client.get("/api/v1/contacts", params={"tenant_id": tenant_id})
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 3
        assert data["page"] == 1
        assert len(data["items"]) >= 3

    async def test_list_contacts_pagination(self, client, tenant_id):
        """Test contacts pagination."""
        # Create 5 contacts
        for i in range(5):
            payload = {
                "email": f"contact{i}@example.com",
                "first_name": f"Contact{i}",
                "tenant_id": tenant_id,
            }
            client.post("/api/v1/contacts", json=payload)
        
        # Get first page with page_size=2
        response = client.get(
            "/api/v1/contacts",
            params={"tenant_id": tenant_id, "page": 1, "page_size": 2},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 2

    async def test_update_contact(self, client, tenant_id):
        """Test updating a contact."""
        # Create contact
        payload = {
            "email": "update@example.com",
            "first_name": "Old Name",
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/contacts", json=payload)
        contact_id = create_response.json()["id"]
        
        # Update contact
        update_payload = {
            "first_name": "New Name",
            "job_title": "Senior Developer",
        }
        response = client.put(
            f"/api/v1/contacts/{contact_id}",
            json=update_payload,
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "New Name"
        assert data["job_title"] == "Senior Developer"
        assert data["email"] == payload["email"]

    async def test_delete_contact(self, client, tenant_id):
        """Test deleting a contact (soft delete)."""
        # Create contact
        payload = {
            "email": "delete@example.com",
            "first_name": "Delete Me",
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/contacts", json=payload)
        contact_id = create_response.json()["id"]
        
        # Delete contact
        delete_response = client.delete(
            f"/api/v1/contacts/{contact_id}",
            params={"tenant_id": tenant_id, "soft": True},
        )
        
        assert delete_response.status_code == 204
        
        # Verify contact is deleted
        get_response = client.get(f"/api/v1/contacts/{contact_id}", params={"tenant_id": tenant_id})
        assert get_response.status_code == 404

    async def test_list_contacts_filter_by_industry(self, client, tenant_id):
        """Test filtering contacts by industry."""
        # Create contacts with different industries
        for industry in ["Tech", "Finance", "Tech"]:
            payload = {
                "email": f"{industry.lower()}@example.com",
                "first_name": industry,
                "industry": industry,
                "tenant_id": tenant_id,
            }
            client.post("/api/v1/contacts", json=payload)
        
        # Filter by industry
        response = client.get(
            "/api/v1/contacts",
            params={"tenant_id": tenant_id, "industry": "Tech"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 2
        for item in data["items"]:
            assert item["industry"] == "Tech"

    async def test_email_normalization(self, client, tenant_id):
        """Test that emails are normalized to lowercase."""
        payload = {
            "email": "John.Doe@Example.COM",
            "first_name": "John",
            "tenant_id": tenant_id,
        }
        
        response = client.post("/api/v1/contacts", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "john.doe@example.com"
