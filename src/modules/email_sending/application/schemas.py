"""Email Sending module DTOs and request/response schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class EmailSendLogBase(BaseModel):
    """Base email send log schema."""

    recipient_email: str
    esp_provider: str
    status: str = "queued"


class EmailSendLogCreateRequest(EmailSendLogBase):
    """Request schema for creating email send log."""

    tenant_id: UUID
    contact_id: UUID
    campaign_id: UUID
    idempotency_key: str


class EmailSendLogUpdateRequest(BaseModel):
    """Request schema for updating email send log status."""

    status: str
    timestamp: Optional[datetime] = None


class EmailSendLogResponse(EmailSendLogBase):
    """Response schema for email send log."""

    id: UUID
    tenant_id: UUID
    contact_id: UUID
    campaign_id: UUID
    idempotency_key: str
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    first_opened_at: Optional[datetime] = None
    last_opened_at: Optional[datetime] = None
    first_clicked_at: Optional[datetime] = None
    last_clicked_at: Optional[datetime] = None
    bounced_at: Optional[datetime] = None
    complained_at: Optional[datetime] = None
    unsubscribed_at: Optional[datetime] = None
    bounce_type: Optional[str] = None
    retry_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EmailSendLogListResponse(BaseModel):
    """Response schema for email send log list with pagination."""

    total: int
    page: int
    page_size: int
    items: list[EmailSendLogResponse]
