"""Contact repository - data access layer."""

from typing import Optional, List
from uuid import UUID

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.contacts.domain.models import Contact, ContactStatus
from src.modules.contacts.application.schemas import ContactFilterRequest


class ContactRepository:
    """Repository for Contact entity."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, tenant_id: UUID, **kwargs) -> Contact:
        """Create a new contact."""
        contact = Contact(tenant_id=tenant_id, **kwargs)
        self.session.add(contact)
        await self.session.flush()
        return contact

    async def get_by_id(self, contact_id: UUID, tenant_id: UUID) -> Optional[Contact]:
        """Get contact by ID (with tenant isolation)."""
        stmt = select(Contact).where(
            and_(
                Contact.id == contact_id,
                Contact.tenant_id == tenant_id,
                Contact.deleted_at.is_(None),  # Exclude soft-deleted
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str, tenant_id: UUID) -> Optional[Contact]:
        """Get contact by email (with tenant isolation)."""
        stmt = select(Contact).where(
            and_(
                func.lower(Contact.email) == email.lower(),
                Contact.tenant_id == tenant_id,
                Contact.deleted_at.is_(None),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_tenant(
        self,
        tenant_id: UUID,
        filters: Optional[ContactFilterRequest] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[List[Contact], int]:
        """List contacts for a tenant with optional filtering."""
        base_stmt = select(Contact).where(
            and_(
                Contact.tenant_id == tenant_id,
                Contact.deleted_at.is_(None),
            )
        )

        # Apply filters
        if filters:
            conditions = []
            
            if filters.status:
                conditions.append(Contact.status == filters.status)
            
            if filters.industry:
                conditions.append(Contact.industry == filters.industry)
            
            if filters.country_code:
                conditions.append(Contact.country_code == filters.country_code)
            
            if filters.search:
                search_term = f"%{filters.search}%"
                conditions.append(
                    or_(
                        Contact.email.ilike(search_term),
                        Contact.first_name.ilike(search_term),
                        Contact.last_name.ilike(search_term),
                        Contact.company_name.ilike(search_term),
                    )
                )
            
            if conditions:
                base_stmt = base_stmt.where(and_(*conditions))

        # Get total count
        count_stmt = select(func.count(Contact.id)).select_from(base_stmt.subquery())
        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar()

        # Apply pagination
        stmt = base_stmt.offset(skip).limit(limit).order_by(Contact.created_at.desc())
        result = await self.session.execute(stmt)
        contacts = result.scalars().all()

        return contacts, total

    async def update(self, contact: Contact, **kwargs) -> Contact:
        """Update contact fields."""
        for key, value in kwargs.items():
            if value is not None and hasattr(contact, key):
                setattr(contact, key, value)
        
        await self.session.flush()
        return contact

    async def delete_soft(self, contact: Contact) -> Contact:
        """Soft delete a contact."""
        contact.status = ContactStatus.GDPR_DELETED.value
        contact.mark_as_deleted()
        await self.session.flush()
        return contact

    async def delete_hard(self, contact_id: UUID, tenant_id: UUID) -> bool:
        """Hard delete a contact (use with caution)."""
        stmt = select(Contact).where(
            and_(
                Contact.id == contact_id,
                Contact.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(stmt)
        contact = result.scalar_one_or_none()
        
        if contact:
            await self.session.delete(contact)
            await self.session.flush()
            return True
        
        return False

    async def bulk_create(self, tenant_id: UUID, contacts_data: List[dict]) -> List[Contact]:
        """Bulk create contacts."""
        contacts = [Contact(tenant_id=tenant_id, **data) for data in contacts_data]
        self.session.add_all(contacts)
        await self.session.flush()
        return contacts

    async def count_by_status(self, tenant_id: UUID, status: str) -> int:
        """Count contacts by status."""
        stmt = select(func.count(Contact.id)).where(
            and_(
                Contact.tenant_id == tenant_id,
                Contact.status == status,
                Contact.deleted_at.is_(None),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def exists_by_email(self, email: str, tenant_id: UUID) -> bool:
        """Check if contact with email exists."""
        stmt = select(
            select(Contact).where(
                and_(
                    func.lower(Contact.email) == email.lower(),
                    Contact.tenant_id == tenant_id,
                    Contact.deleted_at.is_(None),
                )
            ).exists()
        )
        result = await self.session.execute(stmt)
        return result.scalar()
