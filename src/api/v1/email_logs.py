"""Email sending logs API endpoints."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_db
from src.shared.exceptions import NotFoundError
from src.modules.email_sending.application.use_cases import (
    CreateEmailSendLogUseCase,
    GetEmailSendLogUseCase,
    UpdateEmailStatusUseCase,
    ListEmailSendLogsUseCase,
)
from src.modules.email_sending.application.schemas import (
    EmailSendLogCreateRequest,
    EmailSendLogUpdateRequest,
    EmailSendLogResponse,
    EmailSendLogListResponse,
)

router = APIRouter(prefix="/email-logs", tags=["email-logs"])


@router.post("", response_model=EmailSendLogResponse, status_code=201)
async def create_email_log(
    request: EmailSendLogCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> EmailSendLogResponse:
    """Create an email send log entry."""
    try:
        use_case = CreateEmailSendLogUseCase(db)
        log = await use_case.execute(
            tenant_id=request.tenant_id,
            contact_id=request.contact_id,
            campaign_id=request.campaign_id,
            idempotency_key=request.idempotency_key,
            esp_provider=request.esp_provider,
            recipient_email=request.recipient_email,
        )
        await db.commit()
        await db.refresh(log)
        return EmailSendLogResponse.from_orm(log)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{log_id}", response_model=EmailSendLogResponse)
async def get_email_log(
    log_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
) -> EmailSendLogResponse:
    """Get email send log by ID."""
    try:
        use_case = GetEmailSendLogUseCase(db)
        log = await use_case.execute(log_id, tenant_id)
        return EmailSendLogResponse.from_orm(log)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=EmailSendLogListResponse)
async def list_email_logs(
    tenant_id: UUID = Query(...),
    campaign_id: Optional[UUID] = Query(None),
    contact_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> EmailSendLogListResponse:
    """List email send logs with optional filtering."""
    try:
        use_case = ListEmailSendLogsUseCase(db)
        skip = (page - 1) * page_size
        logs, total = await use_case.execute(
            tenant_id=tenant_id,
            campaign_id=campaign_id,
            contact_id=contact_id,
            status=status,
            skip=skip,
            limit=page_size,
        )
        return EmailSendLogListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[EmailSendLogResponse.from_orm(log) for log in logs],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{log_id}/status", response_model=EmailSendLogResponse)
async def update_email_status(
    log_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    request: EmailSendLogUpdateRequest = None,
    db: AsyncSession = Depends(get_db),
) -> EmailSendLogResponse:
    """Update email delivery status."""
    try:
        use_case = UpdateEmailStatusUseCase(db)
        log = await use_case.execute(
            log_id=log_id,
            tenant_id=tenant_id,
            status=request.status,
            timestamp=request.timestamp,
        )
        await db.commit()
        await db.refresh(log)
        return EmailSendLogResponse.from_orm(log)
    except NotFoundError as e:
        await db.rollback()
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
