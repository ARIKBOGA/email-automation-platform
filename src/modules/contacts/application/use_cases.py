"""Contact use cases - application layer."""

from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.contacts.domain.models import Contact
from src.modules.contacts.infrastructure.repositories import ContactRepository
from src.modules.contacts.application.schemas import (
    ContactCreateRequest,
    ContactUpdateRequest,
    ContactFilterRequest,
)
from src.shared.exceptions import DuplicateError, NotFoundError


class CreateContactUseCase:
    """Use case for creating a new contact."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.repo = ContactRepository(session)

    async def execute(self, request: ContactCreateRequest) -> Contact:
        """Create a new contact.
        
        Raises:
            DuplicateError: If contact with this email already exists.
        """
        # Check if contact already exists
        existing = await self.repo.get_by_email(request.email, request.tenant_id)
        if existing:
            raise DuplicateError(
                "Contact",
                "email",
                request.email,
            )

        # Create contact
        contact = await self.repo.create(
            tenant_id=request.tenant_id,
            email=request.email.lower(),
            first_name=request.first_name,
            last_name=request.last_name,
            company_name=request.company_name,
            job_title=request.job_title,
            country_code=request.country_code,
            preferred_language=request.preferred_language,
            timezone=request.timezone,
            industry=request.industry,
            company_size=request.company_size,
            interests=request.interests,
            consent_given=request.consent_given,
        )

        return contact


class GetContactUseCase:
    """Use case for retrieving a contact."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.repo = ContactRepository(session)

    async def execute(self, contact_id: UUID, tenant_id: UUID) -> Contact:
        """Get contact by ID.
        
        Raises:
            NotFoundError: If contact not found.
        """
        contact = await self.repo.get_by_id(contact_id, tenant_id)
        if not contact:
            raise NotFoundError("Contact", str(contact_id))
        
        return contact


class UpdateContactUseCase:
    """Use case for updating a contact."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.repo = ContactRepository(session)

    async def execute(
        self,
        contact_id: UUID,
        tenant_id: UUID,
        request: ContactUpdateRequest,
    ) -> Contact:
        """Update contact.
        
        Raises:
            NotFoundError: If contact not found.
            DuplicateError: If new email already exists.
        """
        contact = await self.repo.get_by_id(contact_id, tenant_id)
        if not contact:
            raise NotFoundError("Contact", str(contact_id))

        # If email is being changed, check for duplicates
        if request.email and request.email.lower() != contact.email.lower():
            existing = await self.repo.get_by_email(request.email, tenant_id)
            if existing:
                raise DuplicateError("Contact", "email", request.email)

        # Update contact
        contact = await self.repo.update(
            contact,
            email=request.email.lower() if request.email else None,
            first_name=request.first_name,
            last_name=request.last_name,
            company_name=request.company_name,
            job_title=request.job_title,
            country_code=request.country_code,
            preferred_language=request.preferred_language,
            timezone=request.timezone,
            industry=request.industry,
            company_size=request.company_size,
            interests=request.interests,
        )

        return contact


class ListContactsUseCase:
    """Use case for listing contacts."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.repo = ContactRepository(session)

    async def execute(
        self,
        tenant_id: UUID,
        filters: Optional[ContactFilterRequest] = None,
    ) -> tuple[list[Contact], int]:
        """List contacts with optional filtering.
        
        Returns:
            Tuple of (contacts, total_count)
        """
        filters = filters or ContactFilterRequest()
        skip = (filters.page - 1) * filters.page_size
        
        contacts, total = await self.repo.list_by_tenant(
            tenant_id,
            filters=filters,
            skip=skip,
            limit=filters.page_size,
        )
        
        return contacts, total


class DeleteContactUseCase:
    """Use case for deleting a contact."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.repo = ContactRepository(session)

    async def execute(self, contact_id: UUID, tenant_id: UUID, soft: bool = True) -> None:
        """Delete a contact.
        
        Args:
            contact_id: Contact ID
            tenant_id: Tenant ID
            soft: If True, soft delete; if False, hard delete (irreversible)
        
        Raises:
            NotFoundError: If contact not found.
        """
        contact = await self.repo.get_by_id(contact_id, tenant_id)
        if not contact:
            raise NotFoundError("Contact", str(contact_id))

        if soft:
            await self.repo.delete_soft(contact)
        else:
            await self.repo.delete_hard(contact_id, tenant_id)
