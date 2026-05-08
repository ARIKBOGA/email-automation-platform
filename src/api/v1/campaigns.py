"""Campaign API endpoints."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_db
from src.shared.exceptions import NotFoundError
from src.modules.campaigns.infrastructure.repositories import (
    CampaignRepository,
    EmailTemplateRepository,
    SegmentRepository,
)
from src.modules.campaigns.application.schemas import (
    CampaignCreateRequest,
    CampaignUpdateRequest,
    CampaignResponse,
    CampaignListResponse,
    EmailTemplateCreateRequest,
    EmailTemplateUpdateRequest,
    EmailTemplateResponse,
    SegmentCreateRequest,
    SegmentUpdateRequest,
    SegmentResponse,
    SegmentListResponse,
)

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


# ============================================================================
# EMAIL TEMPLATE ENDPOINTS
# ============================================================================

@router.post("/templates", response_model=EmailTemplateResponse, status_code=201)
async def create_template(
    request: EmailTemplateCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> EmailTemplateResponse:
    """Create a new email template."""
    try:
        repo = EmailTemplateRepository(db)
        template = await repo.create(
            tenant_id=request.tenant_id,
            name=request.name,
            description=request.description,
            subject=request.subject,
            preheader=request.preheader,
            html_body=request.html_body,
            text_body=request.text_body,
            available_translations=request.available_translations,
        )
        await db.commit()
        await db.refresh(template)
        return EmailTemplateResponse.from_orm(template)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/templates/{template_id}", response_model=EmailTemplateResponse)
async def get_template(
    template_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
) -> EmailTemplateResponse:
    """Get email template by ID."""
    try:
        repo = EmailTemplateRepository(db)
        template = await repo.get_by_id(template_id, tenant_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
        return EmailTemplateResponse.from_orm(template)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/templates", response_model=list[EmailTemplateResponse])
async def list_templates(
    tenant_id: UUID = Query(...),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> list[EmailTemplateResponse]:
    """List email templates for a tenant."""
    try:
        repo = EmailTemplateRepository(db)
        skip = (page - 1) * page_size
        templates, _ = await repo.list_by_tenant(tenant_id, skip=skip, limit=page_size)
        return [EmailTemplateResponse.from_orm(t) for t in templates]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/templates/{template_id}", response_model=EmailTemplateResponse)
async def update_template(
    template_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    request: EmailTemplateUpdateRequest = None,
    db: AsyncSession = Depends(get_db),
) -> EmailTemplateResponse:
    """Update email template."""
    try:
        repo = EmailTemplateRepository(db)
        template = await repo.get_by_id(template_id, tenant_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
        
        template = await repo.update(template, **request.model_dump(exclude_none=True))
        await db.commit()
        await db.refresh(template)
        return EmailTemplateResponse.from_orm(template)
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SEGMENT ENDPOINTS
# ============================================================================

@router.post("/segments", response_model=SegmentResponse, status_code=201)
async def create_segment(
    request: SegmentCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> SegmentResponse:
    """Create a new segment."""
    try:
        repo = SegmentRepository(db)
        segment = await repo.create(
            tenant_id=request.tenant_id,
            name=request.name,
            description=request.description,
            segment_type=request.segment_type,
            rules=request.rules,
        )
        await db.commit()
        await db.refresh(segment)
        return SegmentResponse.from_orm(segment)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/segments/{segment_id}", response_model=SegmentResponse)
async def get_segment(
    segment_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
) -> SegmentResponse:
    """Get segment by ID."""
    try:
        repo = SegmentRepository(db)
        segment = await repo.get_by_id(segment_id, tenant_id)
        if not segment:
            raise HTTPException(status_code=404, detail="Segment not found")
        return SegmentResponse.from_orm(segment)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/segments", response_model=SegmentListResponse)
async def list_segments(
    tenant_id: UUID = Query(...),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> SegmentListResponse:
    """List segments for a tenant."""
    try:
        repo = SegmentRepository(db)
        skip = (page - 1) * page_size
        segments, total = await repo.list_by_tenant(tenant_id, skip=skip, limit=page_size)
        return SegmentListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[SegmentResponse.from_orm(s) for s in segments],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/segments/{segment_id}", response_model=SegmentResponse)
async def update_segment(
    segment_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    request: SegmentUpdateRequest = None,
    db: AsyncSession = Depends(get_db),
) -> SegmentResponse:
    """Update segment."""
    try:
        repo = SegmentRepository(db)
        segment = await repo.get_by_id(segment_id, tenant_id)
        if not segment:
            raise HTTPException(status_code=404, detail="Segment not found")
        
        segment = await repo.update(segment, **request.model_dump(exclude_none=True))
        await db.commit()
        await db.refresh(segment)
        return SegmentResponse.from_orm(segment)
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# CAMPAIGN ENDPOINTS
# ============================================================================

@router.post("", response_model=CampaignResponse, status_code=201)
async def create_campaign(
    request: CampaignCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Create a new campaign."""
    try:
        repo = CampaignRepository(db)
        campaign = await repo.create(
            tenant_id=request.tenant_id,
            name=request.name,
            campaign_type=request.campaign_type,
            from_name=request.from_name,
            from_email=request.from_email,
            reply_to=request.reply_to,
            template_id=request.template_id,
            segment_ids=request.segment_ids,
            excluded_segment_ids=request.excluded_segment_ids,
        )
        await db.commit()
        await db.refresh(campaign)
        return CampaignResponse.from_orm(campaign)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Get campaign by ID."""
    try:
        repo = CampaignRepository(db)
        campaign = await repo.get_by_id(campaign_id, tenant_id)
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
        return CampaignResponse.from_orm(campaign)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=CampaignListResponse)
async def list_campaigns(
    tenant_id: UUID = Query(...),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> CampaignListResponse:
    """List campaigns for a tenant."""
    try:
        repo = CampaignRepository(db)
        skip = (page - 1) * page_size
        campaigns, total = await repo.list_by_tenant(
            tenant_id,
            status=status,
            skip=skip,
            limit=page_size,
        )
        return CampaignListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[CampaignResponse.from_orm(c) for c in campaigns],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    request: CampaignUpdateRequest = None,
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Update campaign."""
    try:
        repo = CampaignRepository(db)
        campaign = await repo.get_by_id(campaign_id, tenant_id)
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
        
        campaign = await repo.update(campaign, **request.model_dump(exclude_none=True))
        await db.commit()
        await db.refresh(campaign)
        return CampaignResponse.from_orm(campaign)
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{campaign_id}", status_code=204)
async def delete_campaign(
    campaign_id: UUID = Path(...),
    tenant_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete campaign (soft delete)."""
    try:
        repo = CampaignRepository(db)
        campaign = await repo.get_by_id(campaign_id, tenant_id)
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
        
        await repo.delete_soft(campaign)
        await db.commit()
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
