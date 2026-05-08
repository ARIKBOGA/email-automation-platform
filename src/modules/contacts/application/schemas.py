"""Contact module DTOs and request/response schemas."""

from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class ContactBase(BaseModel):
    """Base contact schema with common fields."""

    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    country_code: Optional[str] = None
    preferred_language: Optional[str] = Field(default=None, pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    timezone: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    interests: List[str] = Field(default_factory=list)


class ContactCreateRequest(ContactBase):
    """Request schema for creating a new contact."""

    consent_given: bool = False
    tenant_id: UUID


class ContactUpdateRequest(BaseModel):
    """Request schema for updating a contact."""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    country_code: Optional[str] = None
    preferred_language: Optional[str] = None
    timezone: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    interests: Optional[List[str]] = None


class ContactResponse(ContactBase):
    """Response schema for contact."""

    id: UUID
    tenant_id: UUID
    status: str
    consent_given: bool
    consent_date: Optional[datetime] = None
    last_contacted_at: Optional[datetime] = None
    last_opened_at: Optional[datetime] = None
    last_clicked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ContactListResponse(BaseModel):
    """Response schema for contact list with pagination."""

    total: int
    page: int
    page_size: int
    items: List[ContactResponse]


class ContactFilterRequest(BaseModel):
    """Request schema for filtering contacts."""

    status: Optional[str] = None
    industry: Optional[str] = None
    country_code: Optional[str] = None
    search: Optional[str] = None  # Search by name or email
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
