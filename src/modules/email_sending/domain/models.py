"""Email sending domain models."""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    Index,
    Text,
    JSON,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB

from src.shared.database import Base


class DeliveryStatus(str, Enum):
    """Email delivery status enumeration."""

    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    OPENED = "opened"
    CLICKED = "clicked"
    BOUNCED_SOFT = "bounced_soft"
    BOUNCED_HARD = "bounced_hard"
    COMPLAINED = "complained"
    UNSUBSCRIBED = "unsubscribed"
    FAILED = "failed"


class EmailSendLog(Base):
    """Email send log entity (write-heavy, immutable)."""

    __tablename__ = "email_send_logs"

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
    campaign_id = Column(
        PG_UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    contact_id = Column(
        PG_UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    # Email details (snapshot at time of sending)
    from_email = Column(String(255), nullable=False)
    to_email = Column(String(255), nullable=False, index=True)
    subject = Column(String(255), nullable=False)
    language_sent = Column(String(10), nullable=False)  # "tr+en", "de+en", "en"

    # Idempotency
    idempotency_key = Column(String(255), unique=True, nullable=False, index=True)

    # ESP Provider
    esp_provider = Column(String(50), nullable=False)  # "ses", "mailgun"
    esp_message_id = Column(String(255), nullable=True, index=True)

    # Current status
    status = Column(
        String(20),
        default=DeliveryStatus.QUEUED.value,
        nullable=False,
        index=True,
    )

    # Timeline
    queued_at = Column(DateTime, server_default=func.now(), nullable=False)
    sent_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    first_opened_at = Column(DateTime, nullable=True)
    last_opened_at = Column(DateTime, nullable=True)
    open_count = Column(Integer, default=0, nullable=False)
    first_clicked_at = Column(DateTime, nullable=True)
    clicked_urls = Column(JSONB, default=list, nullable=False)

    # Bounce and complaint tracking
    bounced_at = Column(DateTime, nullable=True)
    bounce_type = Column(String(20), nullable=True)  # "soft", "hard"
    bounce_reason = Column(String(500), nullable=True)
    complained_at = Column(DateTime, nullable=True)
    unsubscribed_at = Column(DateTime, nullable=True)

    # Error handling
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)

    # Additional metadata
    metadata = Column(JSONB, default=dict, nullable=False)

    # Created timestamp (for partitioning)
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)

    __table_args__ = (
        Index("idx_tenant_campaign_sent", "tenant_id", "campaign_id", "sent_at"),
        Index("idx_tenant_contact", "tenant_id", "contact_id"),
        Index("idx_status_created", "status", "created_at"),
        Index("idx_bounced_at", "bounced_at"),
        Index("idx_opened_at", "last_opened_at"),
        # Partitioning hint: Consider monthly partitions on created_at in production
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<EmailSendLog(id={self.id}, to={self.to_email}, "
            f"status={self.status}, esp={self.esp_provider})>"
        )
