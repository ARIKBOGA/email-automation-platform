"""Central model registry - imports all domain models to register them with SQLAlchemy.

This ensures all models are registered with the Base metadata when the app starts,
which is required for Alembic migrations and table creation.
"""

# Import all domain models
from src.modules.contacts.domain import Contact, ContactStatus, ConsentSource
from src.modules.campaigns.domain import (
    Campaign,
    CampaignStatus,
    CampaignType,
    EmailTemplate,
    Segment,
    SegmentType,
)
from src.modules.email_sending.domain import EmailSendLog, DeliveryStatus

__all__ = [
    # Contact models
    "Contact",
    "ContactStatus",
    "ConsentSource",
    # Campaign models
    "Campaign",
    "CampaignStatus",
    "CampaignType",
    "EmailTemplate",
    "Segment",
    "SegmentType",
    # Email sending models
    "EmailSendLog",
    "DeliveryStatus",
]
