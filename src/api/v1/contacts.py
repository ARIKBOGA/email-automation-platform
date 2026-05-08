"""Contact API endpoints."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_db
from src.shared.exceptions import DuplicateError, NotFoundError
from src.modules.contacts.application.schemas import (
    ContactCreateRequest,
    ContactUpdateRequest,
    ContactResponse,
    ContactListResponse,
    ContactFilterRequest,
)
from src.modules.contacts.application.use_cases import (
    CreateContactUseCase,
    GetContactUseCase,
    UpdateContactUseCase,
    ListContactsUseCase,
    DeleteContactUseCase,
)

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("", response_model=ContactResponse, status_code=201)
async def create_contact(
    request: ContactCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> ContactResponse:
    """Create a new contact.
    
    Returns:
        Created contact
        
    Raises:
        400: Validation error or duplicate email
        500: Server error
    """
    try:
        use_case = CreateContactUseCase(db)
        contact = await use_case.execute(request)
        await db.commit()
        await db.refresh(contact)
        return ContactResponse.from_orm(contact)
    except DuplicateError as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(
    contact_id: UUID = Path(..., description="Contact ID"),
    tenant_id: UUID = Query(..., description="Tenant ID"),
    db: AsyncSession = Depends(get_db),
) -> ContactResponse:
    """Get a contact by ID.
    
    Returns:
        Contact details
        
    Raises:
        404: Contact not found
    """
    try:
        use_case = GetContactUseCase(db)
        contact = await use_case.execute(contact_id, tenant_id)
        return ContactResponse.from_orm(contact)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.get("", response_model=ContactListResponse)
async def list_contacts(
    tenant_id: UUID = Query(..., description="Tenant ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    industry: Optional[str] = Query(None, description="Filter by industry"),
    country_code: Optional[str] = Query(None, description="Filter by country code"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
) -> ContactListResponse:
    """List contacts with optional filtering.
    
    Returns:
        Paginated list of contacts
    """
    try:
        filters = ContactFilterRequest(
            status=status,
            industry=industry,
            country_code=country_code,
            search=search,
            page=page,
            page_size=page_size,
        )
        
        use_case = ListContactsUseCase(db)
        contacts, total = await use_case.execute(tenant_id, filters)
        
        return ContactListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[ContactResponse.from_orm(c) for c in contacts],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: UUID = Path(..., description="Contact ID"),
    tenant_id: UUID = Query(..., description="Tenant ID"),
    request: ContactUpdateRequest = None,
    db: AsyncSession = Depends(get_db),
) -> ContactResponse:
    """Update a contact.
    
    Returns:
        Updated contact
        
    Raises:
        404: Contact not found
        400: Validation error or duplicate email
    """
    try:
        use_case = UpdateContactUseCase(db)
        contact = await use_case.execute(contact_id, tenant_id, request)
        await db.commit()
        await db.refresh(contact)
        return ContactResponse.from_orm(contact)
    except NotFoundError as e:
        await db.rollback()
        raise HTTPException(status_code=404, detail=e.message)
    except DuplicateError as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{contact_id}", status_code=204)
async def delete_contact(
    contact_id: UUID = Path(..., description="Contact ID"),
    tenant_id: UUID = Query(..., description="Tenant ID"),
    soft: bool = Query(True, description="Soft delete (default) or hard delete"),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a contact.
    
    Raises:
        404: Contact not found
    """
    try:
        use_case = DeleteContactUseCase(db)
        await use_case.execute(contact_id, tenant_id, soft=soft)
        await db.commit()
    except NotFoundError as e:
        await db.rollback()
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
