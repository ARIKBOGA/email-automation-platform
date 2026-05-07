"""Contact domain models."""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    JSON,
    Index,
    ForeignKey,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import declarative_base, relationship

from src.shared.database import Base


class ContactStatus(str, Enum):
    """Contact status enumeration."""

    ACTIVE = "active"
    UNSUBSCRIBED = "unsubscribed"
    BOUNCED = "bounced"
    COMPLAINED = "complained"
    GDPR_DELETED = "gdpr_deleted"


class ConsentSource(str, Enum):
    """Source of consent enumeration."""

    IMPORT = "import"
    DISCOVERY = "discovery"
    SIGNUP_FORM = "signup_form"
    API = "api"


class Contact(Base):
    """Contact/Customer entity."""

    __tablename__ = "contacts"

    # Primary identifiers
    id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        index=True,
    )
    tenant_id = Column(
        PG_UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    # Basic information
    email = Column(String(255), nullable=False, index=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    company_name = Column(String(255), nullable=True)
    job_title = Column(String(100), nullable=True)

    # Location & Language
    country_code = Column(String(2), nullable=True, index=True)  # ISO 3166-1 alpha-2
    continent = Column(String(20), nullable=True)
    preferred_language = Column(String(5), nullable=True)  # BCP-47
    timezone = Column(String(50), nullable=True)  # IANA timezone

    # Classification
    industry = Column(String(100), nullable=True, index=True)
    company_size = Column(String(20), nullable=True)  # "1-10", "11-50", etc.
    interests = Column(JSON, default=list, nullable=False)  # Array of tags

    # Status & Compliance
    status = Column(
        String(20),
        default=ContactStatus.ACTIVE.value,
        nullable=False,
        index=True,
    )
    consent_given = Column(Boolean, default=False, nullable=False)
    consent_source = Column(String(20), nullable=True)
    consent_date = Column(DateTime, nullable=True)
    consent_ip = Column(String(45), nullable=True)  # IPv4 or IPv6

    # Discovery Information
    discovery_source = Column(String(50), nullable=True)  # "linkedin", "google", etc.
    discovery_url = Column(String(500), nullable=True)

    # Engagement Tracking
    last_contacted_at = Column(DateTime, nullable=True)
    last_opened_at = Column(DateTime, nullable=True)
    last_clicked_at = Column(DateTime, nullable=True)

    # CRM Fields
    trade_shows = Column(JSON, default=list, nullable=False)  # Array
    notes = Column(String(1000), nullable=True)
    custom_fields = Column(JSON, default=dict, nullable=False)  # JSONB for extensibility

    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime, nullable=True)  # Soft delete

    # Indexes for better query performance
    __table_args__ = (
        Index("idx_tenant_email", "tenant_id", "email", unique=True),
        Index("idx_tenant_status", "tenant_id", "status"),
        Index("idx_tenant_country", "tenant_id", "country_code"),
        Index("idx_tenant_industry", "tenant_id", "industry"),
        Index("idx_created_at", "created_at"),
        Index("idx_last_contacted", "last_contacted_at"),
        UniqueConstraint("tenant_id", "email", name="uq_tenant_email"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Contact(id={self.id}, email={self.email}, status={self.status})>"

    @property
    def full_name(self) -> str:
        """Get contact's full name."""
        name_parts = [part for part in [self.first_name, self.last_name] if part]
        return " ".join(name_parts) or self.email

    def is_deleted(self) -> bool:
        """Check if contact is soft-deleted."""
        return self.deleted_at is not None

    def mark_as_deleted(self) -> None:
        """Soft delete the contact."""
        self.deleted_at = datetime.utcnow()
