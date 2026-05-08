"""Email Sending domain use cases."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.email_sending.domain.models import EmailSendLog, DeliveryStatus
from src.modules.email_sending.infrastructure.repositories import EmailSendLogRepository
from src.shared.exceptions import NotFoundError


class CreateEmailSendLogUseCase:
    """Use case for creating email send log entry."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.repo = EmailSendLogRepository(session)

    async def execute(
        self,
        tenant_id: UUID,
        contact_id: UUID,
        campaign_id: UUID,
        idempotency_key: str,
        esp_provider: str,
        recipient_email: str,
    ) -> EmailSendLog:
        """Create email send log entry.
        
        Args:
            tenant_id: Tenant identifier
            contact_id: Contact identifier
            campaign_id: Campaign identifier
            idempotency_key: Unique key for idempotency
            esp_provider: Email service provider (sendgrid, mailgun, etc)
            recipient_email: Recipient email address
            
        Returns:
            Created EmailSendLog entry
        """
        log_entry = await self.repo.create(
            tenant_id=tenant_id,
            contact_id=contact_id,
            campaign_id=campaign_id,
            idempotency_key=idempotency_key,
            esp_provider=esp_provider,
            recipient_email=recipient_email,
            status=DeliveryStatus.QUEUED.value,
        )
        return log_entry


class GetEmailSendLogUseCase:
    """Use case for retrieving email send log."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.repo = EmailSendLogRepository(session)

    async def execute(self, log_id: UUID, tenant_id: UUID) -> EmailSendLog:
        """Get email send log by ID.
        
        Raises:
            NotFoundError: If log not found
        """
        log = await self.repo.get_by_id(log_id, tenant_id)
        if not log:
            raise NotFoundError(message=f"Email log {log_id} not found")
        return log


class UpdateEmailStatusUseCase:
    """Use case for updating email delivery status."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.repo = EmailSendLogRepository(session)

    async def execute(
        self,
        log_id: UUID,
        tenant_id: UUID,
        status: str,
        timestamp: Optional[datetime] = None,
    ) -> EmailSendLog:
        """Update email delivery status.
        
        Args:
            log_id: Email log ID
            tenant_id: Tenant ID
            status: New delivery status
            timestamp: When status changed (defaults to now)
            
        Raises:
            NotFoundError: If log not found
        """
        log = await self.repo.get_by_id(log_id, tenant_id)
        if not log:
            raise NotFoundError(message=f"Email log {log_id} not found")

        if timestamp is None:
            timestamp = datetime.utcnow()

        # Update status based on type
        if status == DeliveryStatus.SENT.value:
            log.sent_at = timestamp
        elif status == DeliveryStatus.DELIVERED.value:
            log.delivered_at = timestamp
        elif status == DeliveryStatus.OPENED.value:
            log.last_opened_at = timestamp
            if log.first_opened_at is None:
                log.first_opened_at = timestamp
        elif status == DeliveryStatus.CLICKED.value:
            log.last_clicked_at = timestamp
            if log.first_clicked_at is None:
                log.first_clicked_at = timestamp
        elif status == DeliveryStatus.BOUNCED_SOFT.value:
            log.bounced_at = timestamp
            log.bounce_type = "soft"
        elif status == DeliveryStatus.BOUNCED_HARD.value:
            log.bounced_at = timestamp
            log.bounce_type = "hard"
        elif status == DeliveryStatus.COMPLAINED.value:
            log.complained_at = timestamp
        elif status == DeliveryStatus.UNSUBSCRIBED.value:
            log.unsubscribed_at = timestamp

        log.status = status
        await self.repo.update(log)
        return log


class ListEmailSendLogsUseCase:
    """Use case for listing email send logs."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.repo = EmailSendLogRepository(session)

    async def execute(
        self,
        tenant_id: UUID,
        campaign_id: Optional[UUID] = None,
        contact_id: Optional[UUID] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[EmailSendLog], int]:
        """List email send logs with optional filters.
        
        Args:
            tenant_id: Tenant identifier
            campaign_id: Filter by campaign (optional)
            contact_id: Filter by contact (optional)
            status: Filter by delivery status (optional)
            skip: Pagination offset
            limit: Pagination limit
            
        Returns:
            Tuple of (logs, total_count)
        """
        return await self.repo.list_by_tenant(
            tenant_id=tenant_id,
            campaign_id=campaign_id,
            contact_id=contact_id,
            status=status,
            skip=skip,
            limit=limit,
        )
