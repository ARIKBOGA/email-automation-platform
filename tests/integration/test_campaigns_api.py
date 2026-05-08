"""Integration tests for Campaign API endpoints."""

import pytest
from uuid import uuid4
from fastapi.testclient import TestClient

from src.main import app


@pytest.mark.integration
class TestCampaignsAPI:
    """Test Campaign API endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture
    def tenant_id(self):
        """Create test tenant ID."""
        return str(uuid4())

    async def test_create_email_template(self, client, tenant_id):
        """Test creating an email template."""
        payload = {
            "name": "Welcome Email",
            "subject": "Welcome to our platform",
            "preheader": "Get started today",
            "html_body": "<html><body>Welcome!</body></html>",
            "text_body": "Welcome!",
            "available_translations": ["en"],
            "tenant_id": tenant_id,
        }
        
        response = client.post("/api/v1/campaigns/templates", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == payload["name"]
        assert data["subject"] == payload["subject"]
        assert data["version"] == 1
        assert data["is_active"] is True

    async def test_get_email_template(self, client, tenant_id):
        """Test retrieving an email template."""
        # Create template
        payload = {
            "name": "Test Template",
            "subject": "Test Subject",
            "html_body": "<html></html>",
            "text_body": "Test",
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/campaigns/templates", json=payload)
        template_id = create_response.json()["id"]
        
        # Get template
        response = client.get(
            f"/api/v1/campaigns/templates/{template_id}",
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == template_id
        assert data["name"] == payload["name"]

    async def test_create_segment(self, client, tenant_id):
        """Test creating a segment."""
        payload = {
            "name": "VIP Customers",
            "description": "Our best customers",
            "segment_type": "static",
            "tenant_id": tenant_id,
        }
        
        response = client.post("/api/v1/campaigns/segments", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == payload["name"]
        assert data["segment_type"] == "static"
        assert data["contact_count"] == 0

    async def test_get_segment(self, client, tenant_id):
        """Test retrieving a segment."""
        # Create segment
        payload = {
            "name": "Test Segment",
            "segment_type": "static",
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/campaigns/segments", json=payload)
        segment_id = create_response.json()["id"]
        
        # Get segment
        response = client.get(
            f"/api/v1/campaigns/segments/{segment_id}",
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == segment_id

    async def test_list_segments(self, client, tenant_id):
        """Test listing segments."""
        # Create segments
        for i in range(3):
            payload = {
                "name": f"Segment {i}",
                "segment_type": "static",
                "tenant_id": tenant_id,
            }
            client.post("/api/v1/campaigns/segments", json=payload)
        
        # List segments
        response = client.get(
            "/api/v1/campaigns/segments",
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 3
        assert len(data["items"]) >= 3

    async def test_create_campaign(self, client, tenant_id):
        """Test creating a campaign."""
        # First create template
        template_payload = {
            "name": "Campaign Template",
            "subject": "Subject",
            "html_body": "<html></html>",
            "text_body": "Text",
            "tenant_id": tenant_id,
        }
        template_response = client.post("/api/v1/campaigns/templates", json=template_payload)
        template_id = template_response.json()["id"]
        
        # Create campaign
        campaign_payload = {
            "name": "Test Campaign",
            "campaign_type": "marketing",
            "from_name": "John Doe",
            "from_email": "john@example.com",
            "template_id": template_id,
            "segment_ids": [],
            "tenant_id": tenant_id,
        }
        
        response = client.post("/api/v1/campaigns", json=campaign_payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == campaign_payload["name"]
        assert data["status"] == "draft"
        assert data["template_id"] == template_id

    async def test_get_campaign(self, client, tenant_id):
        """Test retrieving a campaign."""
        # Create template
        template_payload = {
            "name": "Template",
            "subject": "Subject",
            "html_body": "<html></html>",
            "text_body": "Text",
            "tenant_id": tenant_id,
        }
        template_response = client.post("/api/v1/campaigns/templates", json=template_payload)
        template_id = template_response.json()["id"]
        
        # Create campaign
        campaign_payload = {
            "name": "My Campaign",
            "from_name": "Sender",
            "from_email": "sender@example.com",
            "template_id": template_id,
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/campaigns", json=campaign_payload)
        campaign_id = create_response.json()["id"]
        
        # Get campaign
        response = client.get(
            f"/api/v1/campaigns/{campaign_id}",
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == campaign_id
        assert data["name"] == campaign_payload["name"]

    async def test_list_campaigns(self, client, tenant_id):
        """Test listing campaigns."""
        # Create template
        template_payload = {
            "name": "Template",
            "subject": "Subject",
            "html_body": "<html></html>",
            "text_body": "Text",
            "tenant_id": tenant_id,
        }
        template_response = client.post("/api/v1/campaigns/templates", json=template_payload)
        template_id = template_response.json()["id"]
        
        # Create campaigns
        for i in range(3):
            campaign_payload = {
                "name": f"Campaign {i}",
                "from_name": "Sender",
                "from_email": "sender@example.com",
                "template_id": template_id,
                "tenant_id": tenant_id,
            }
            client.post("/api/v1/campaigns", json=campaign_payload)
        
        # List campaigns
        response = client.get(
            "/api/v1/campaigns",
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 3
        assert len(data["items"]) >= 3

    async def test_update_campaign(self, client, tenant_id):
        """Test updating a campaign."""
        # Create template
        template_payload = {
            "name": "Template",
            "subject": "Subject",
            "html_body": "<html></html>",
            "text_body": "Text",
            "tenant_id": tenant_id,
        }
        template_response = client.post("/api/v1/campaigns/templates", json=template_payload)
        template_id = template_response.json()["id"]
        
        # Create campaign
        campaign_payload = {
            "name": "Original Name",
            "from_name": "Sender",
            "from_email": "sender@example.com",
            "template_id": template_id,
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/campaigns", json=campaign_payload)
        campaign_id = create_response.json()["id"]
        
        # Update campaign
        update_payload = {
            "name": "Updated Name",
            "from_name": "New Sender",
        }
        response = client.put(
            f"/api/v1/campaigns/{campaign_id}",
            json=update_payload,
            params={"tenant_id": tenant_id},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["from_name"] == "New Sender"

    async def test_delete_campaign(self, client, tenant_id):
        """Test deleting a campaign."""
        # Create template
        template_payload = {
            "name": "Template",
            "subject": "Subject",
            "html_body": "<html></html>",
            "text_body": "Text",
            "tenant_id": tenant_id,
        }
        template_response = client.post("/api/v1/campaigns/templates", json=template_payload)
        template_id = template_response.json()["id"]
        
        # Create campaign
        campaign_payload = {
            "name": "Campaign to Delete",
            "from_name": "Sender",
            "from_email": "sender@example.com",
            "template_id": template_id,
            "tenant_id": tenant_id,
        }
        create_response = client.post("/api/v1/campaigns", json=campaign_payload)
        campaign_id = create_response.json()["id"]
        
        # Delete campaign
        delete_response = client.delete(
            f"/api/v1/campaigns/{campaign_id}",
            params={"tenant_id": tenant_id},
        )
        
        assert delete_response.status_code == 204
        
        # Verify campaign is deleted
        get_response = client.get(
            f"/api/v1/campaigns/{campaign_id}",
            params={"tenant_id": tenant_id},
        )
        assert get_response.status_code == 404
