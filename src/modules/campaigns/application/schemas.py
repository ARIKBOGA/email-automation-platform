"""Campaign module DTOs and request/response schemas."""

from datetime import datetime, time
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class EmailTemplateBase(BaseModel):
    """Base email template schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    subject: str = Field(..., min_length=1, max_length=255)
    preheader: Optional[str] = None
    html_body: str
    text_body: str
    available_translations: List[str] = Field(default_factory=list)


class EmailTemplateCreateRequest(EmailTemplateBase):
    """Request schema for creating email template."""

    tenant_id: UUID


class EmailTemplateUpdateRequest(BaseModel):
    """Request schema for updating email template."""

    name: Optional[str] = None
    description: Optional[str] = None
    subject: Optional[str] = None
    preheader: Optional[str] = None
    html_body: Optional[str] = None
    text_body: Optional[str] = None
    available_translations: Optional[List[str]] = None
    is_active: Optional[bool] = None


class EmailTemplateResponse(EmailTemplateBase):
    """Response schema for email template."""

    id: UUID
    tenant_id: UUID
    version: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CampaignBase(BaseModel):
    """Base campaign schema."""

    name: str = Field(..., min_length=1, max_length=255)
    campaign_type: str = Field(default="marketing")
    from_name: str = Field(..., min_length=1, max_length=255)
    from_email: str = Field(...)
    reply_to: Optional[str] = None
    template_id: UUID
    segment_ids: List[UUID] = Field(default_factory=list)
    excluded_segment_ids: List[UUID] = Field(default_factory=list)


class CampaignCreateRequest(CampaignBase):
    """Request schema for creating campaign."""

    tenant_id: UUID


class CampaignUpdateRequest(BaseModel):
    """Request schema for updating campaign."""

    name: Optional[str] = None
    from_name: Optional[str] = None
    from_email: Optional[str] = None
    reply_to: Optional[str] = None
    segment_ids: Optional[List[UUID]] = None
    excluded_segment_ids: Optional[List[UUID]] = None
    status: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class CampaignScheduleRequest(BaseModel):
    """Request schema for scheduling a campaign."""

    scheduled_at: datetime
    send_timezone: str = Field(default="UTC")
    daily_limit: Optional[int] = None
    respect_business_hours: bool = False
    business_hours_start: Optional[time] = None
    business_hours_end: Optional[time] = None


class CampaignResponse(CampaignBase):
    """Response schema for campaign."""

    id: UUID
    tenant_id: UUID
    status: str
    scheduled_at: Optional[datetime] = None
    total_contacts: int
    sent_count: int
    opened_count: int
    clicked_count: int
    bounced_count: int
    unsubscribed_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CampaignListResponse(BaseModel):
    """Response schema for campaign list with pagination."""

    total: int
    page: int
    page_size: int
    items: List[CampaignResponse]


class SegmentBase(BaseModel):
    """Base segment schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    segment_type: str = Field(default="static")


class SegmentCreateRequest(SegmentBase):
    """Request schema for creating segment."""

    tenant_id: UUID
    rules: Optional[dict] = None  # For dynamic segments


class SegmentUpdateRequest(BaseModel):
    """Request schema for updating segment."""

    name: Optional[str] = None
    description: Optional[str] = None
    rules: Optional[dict] = None


class SegmentResponse(SegmentBase):
    """Response schema for segment."""

    id: UUID
    tenant_id: UUID
    contact_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SegmentListResponse(BaseModel):
    """Response schema for segment list with pagination."""

    total: int
    page: int
    page_size: int
    items: List[SegmentResponse]
