"""Campaign and Email Template domain models."""

from datetime import datetime, time
from enum import Enum
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    Time,
    JSON,
    ForeignKey,
    Index,
    UniqueConstraint,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB

from src.shared.database import Base


class CampaignStatus(str, Enum):
    """Campaign status enumeration."""

    DRAFT = "draft"
    SCHEDULED = "scheduled"
    SENDING = "sending"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CampaignType(str, Enum):
    """Campaign type enumeration."""

    MARKETING = "marketing"
    NEW_PRODUCT = "new_product"
    REMINDER = "reminder"
    FOLLOW_UP = "follow_up"
    REENGAGEMENT = "reengagement"
    TRANSACTIONAL = "transactional"


class SegmentType(str, Enum):
    """Segment type enumeration."""

    STATIC = "static"
    DYNAMIC = "dynamic"


class Campaign(Base):
    """Campaign entity."""

    __tablename__ = "campaigns"

    # Identifiers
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
    name = Column(String(255), nullable=False)
    campaign_type = Column(String(50), default=CampaignType.MARKETING.value, nullable=False)

    # Status
    status = Column(
        String(20),
        default=CampaignStatus.DRAFT.value,
        nullable=False,
        index=True,
    )

    # Email Content
    from_name = Column(String(255), nullable=False)
    from_email = Column(String(255), nullable=False)
    reply_to = Column(String(255), nullable=True)
    template_id = Column(
        PG_UUID(as_uuid=True),
        ForeignKey("email_templates.id"),
        nullable=False,
    )

    # Segmentation
    segment_ids = Column(JSONB, default=list, nullable=False)  # List[UUID]
    excluded_segment_ids = Column(JSONB, default=list, nullable=False)

    # Scheduling
    scheduled_at = Column(DateTime, nullable=True)
    send_timezone = Column(String(50), default="UTC", nullable=False)

    # Rate limiting
    daily_limit = Column(Integer, nullable=True)
    respect_business_hours = Column(Boolean, default=False, nullable=False)
    business_hours_start = Column(Time, nullable=True)
    business_hours_end = Column(Time, nullable=True)

    # Statistics
    total_contacts = Column(Integer, default=0, nullable=False)
    sent_count = Column(Integer, default=0, nullable=False)
    opened_count = Column(Integer, default=0, nullable=False)
    clicked_count = Column(Integer, default=0, nullable=False)
    bounced_count = Column(Integer, default=0, nullable=False)
    unsubscribed_count = Column(Integer, default=0, nullable=False)

    # Follow-up chain
    parent_campaign_id = Column(PG_UUID(as_uuid=True), nullable=True)
    follow_up_delay_days = Column(Integer, nullable=True)
    follow_up_condition = Column(String(50), nullable=True)  # "not_opened", "not_clicked"

    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index("idx_tenant_status", "tenant_id", "status"),
        Index("idx_scheduled_at", "scheduled_at"),
        Index("idx_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Campaign(id={self.id}, name={self.name}, status={self.status})>"


class EmailTemplate(Base):
    """Email Template entity."""

    __tablename__ = "email_templates"

    # Identifiers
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

    # Content information
    name = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)

    # Email content (English source)
    subject = Column(String(255), nullable=False)
    preheader = Column(String(255), nullable=True)
    html_body = Column(Text, nullable=False)  # Jinja2 template
    text_body = Column(Text, nullable=False)  # Plain text fallback

    # Supported tokens (whitelist)
    allowed_tokens = Column(JSONB, default=list, nullable=False)

    # Translations
    available_translations = Column(JSONB, default=list, nullable=False)  # ["tr", "de"]

    # Versioning
    version = Column(Integer, default=1, nullable=False)
    parent_template_id = Column(PG_UUID(as_uuid=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_tenant_name", "tenant_id", "name"),
        Index("idx_tenant_active", "tenant_id", "is_active"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<EmailTemplate(id={self.id}, name={self.name}, version={self.version})>"


class Segment(Base):
    """Segment (Contact Group) entity."""

    __tablename__ = "segments"

    # Identifiers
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
    name = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)

    # Type and rules
    segment_type = Column(String(20), default=SegmentType.STATIC.value, nullable=False)

    # For static segments: contact IDs (stored in junction table)
    # For dynamic segments: rule-based query
    rules = Column(JSONB, nullable=True)  # Rule engine JSON

    # Cache
    contact_count = Column(Integer, default=0, nullable=False)
    last_calculated_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_tenant_type", "tenant_id", "segment_type"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Segment(id={self.id}, name={self.name}, type={self.segment_type})>"
