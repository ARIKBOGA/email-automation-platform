"""Campaign and Template repositories - data access layer."""

from typing import Optional, List
from uuid import UUID

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.campaigns.domain.models import (
    Campaign,
    EmailTemplate,
    Segment,
    CampaignStatus,
)


class EmailTemplateRepository:
    """Repository for EmailTemplate entity."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, tenant_id: UUID, **kwargs) -> EmailTemplate:
        """Create a new email template."""
        template = EmailTemplate(tenant_id=tenant_id, **kwargs)
        self.session.add(template)
        await self.session.flush()
        return template

    async def get_by_id(self, template_id: UUID, tenant_id: UUID) -> Optional[EmailTemplate]:
        """Get template by ID."""
        stmt = select(EmailTemplate).where(
            and_(
                EmailTemplate.id == template_id,
                EmailTemplate.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_tenant(
        self,
        tenant_id: UUID,
        only_active: bool = True,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[List[EmailTemplate], int]:
        """List templates for a tenant."""
        stmt = select(EmailTemplate).where(EmailTemplate.tenant_id == tenant_id)
        
        if only_active:
            stmt = stmt.where(EmailTemplate.is_active.is_(True))

        # Get total count
        count_stmt = select(func.count(EmailTemplate.id)).select_from(stmt.subquery())
        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar()

        # Apply pagination
        stmt = stmt.offset(skip).limit(limit).order_by(EmailTemplate.created_at.desc())
        result = await self.session.execute(stmt)
        templates = result.scalars().all()

        return templates, total

    async def update(self, template: EmailTemplate, **kwargs) -> EmailTemplate:
        """Update template."""
        # Increment version on update
        if any(k in kwargs for k in ['subject', 'html_body', 'text_body']):
            kwargs['version'] = template.version + 1
        
        for key, value in kwargs.items():
            if value is not None and hasattr(template, key):
                setattr(template, key, value)
        
        await self.session.flush()
        return template

    async def deactivate(self, template: EmailTemplate) -> EmailTemplate:
        """Deactivate a template."""
        template.is_active = False
        await self.session.flush()
        return template


class CampaignRepository:
    """Repository for Campaign entity."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, tenant_id: UUID, **kwargs) -> Campaign:
        """Create a new campaign."""
        campaign = Campaign(tenant_id=tenant_id, **kwargs)
        self.session.add(campaign)
        await self.session.flush()
        return campaign

    async def get_by_id(self, campaign_id: UUID, tenant_id: UUID) -> Optional[Campaign]:
        """Get campaign by ID."""
        stmt = select(Campaign).where(
            and_(
                Campaign.id == campaign_id,
                Campaign.tenant_id == tenant_id,
                Campaign.deleted_at.is_(None),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_tenant(
        self,
        tenant_id: UUID,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[List[Campaign], int]:
        """List campaigns for a tenant."""
        stmt = select(Campaign).where(
            and_(
                Campaign.tenant_id == tenant_id,
                Campaign.deleted_at.is_(None),
            )
        )

        if status:
            stmt = stmt.where(Campaign.status == status)

        # Get total count
        count_stmt = select(func.count(Campaign.id)).select_from(stmt.subquery())
        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar()

        # Apply pagination
        stmt = stmt.offset(skip).limit(limit).order_by(Campaign.created_at.desc())
        result = await self.session.execute(stmt)
        campaigns = result.scalars().all()

        return campaigns, total

    async def update(self, campaign: Campaign, **kwargs) -> Campaign:
        """Update campaign."""
        for key, value in kwargs.items():
            if value is not None and hasattr(campaign, key):
                setattr(campaign, key, value)
        
        await self.session.flush()
        return campaign

    async def update_stats(
        self,
        campaign: Campaign,
        sent: int = 0,
        opened: int = 0,
        clicked: int = 0,
        bounced: int = 0,
    ) -> Campaign:
        """Update campaign statistics."""
        campaign.sent_count += sent
        campaign.opened_count += opened
        campaign.clicked_count += clicked
        campaign.bounced_count += bounced
        
        await self.session.flush()
        return campaign

    async def delete_soft(self, campaign: Campaign) -> Campaign:
        """Soft delete campaign."""
        campaign.status = CampaignStatus.CANCELLED.value
        campaign.deleted_at = __import__('datetime').datetime.utcnow()
        await self.session.flush()
        return campaign


class SegmentRepository:
    """Repository for Segment entity."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, tenant_id: UUID, **kwargs) -> Segment:
        """Create a new segment."""
        segment = Segment(tenant_id=tenant_id, **kwargs)
        self.session.add(segment)
        await self.session.flush()
        return segment

    async def get_by_id(self, segment_id: UUID, tenant_id: UUID) -> Optional[Segment]:
        """Get segment by ID."""
        stmt = select(Segment).where(
            and_(
                Segment.id == segment_id,
                Segment.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_tenant(
        self,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[List[Segment], int]:
        """List segments for a tenant."""
        stmt = select(Segment).where(Segment.tenant_id == tenant_id)

        # Get total count
        count_stmt = select(func.count(Segment.id)).select_from(stmt.subquery())
        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar()

        # Apply pagination
        stmt = stmt.offset(skip).limit(limit).order_by(Segment.created_at.desc())
        result = await self.session.execute(stmt)
        segments = result.scalars().all()

        return segments, total

    async def update(self, segment: Segment, **kwargs) -> Segment:
        """Update segment."""
        for key, value in kwargs.items():
            if value is not None and hasattr(segment, key):
                setattr(segment, key, value)
        
        await self.session.flush()
        return segment

    async def update_contact_count(self, segment: Segment, count: int) -> Segment:
        """Update contact count in segment."""
        segment.contact_count = count
        segment.last_calculated_at = __import__('datetime').datetime.utcnow()
        await self.session.flush()
        return segment

    async def delete(self, segment_id: UUID, tenant_id: UUID) -> bool:
        """Delete segment."""
        stmt = select(Segment).where(
            and_(
                Segment.id == segment_id,
                Segment.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(stmt)
        segment = result.scalar_one_or_none()
        
        if segment:
            await self.session.delete(segment)
            await self.session.flush()
            return True
        
        return False
