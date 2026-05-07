"""Integration tests for database migrations."""

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.database import async_session


@pytest.mark.integration
class TestMigrations:
    """Test database schema and migrations."""

    async def test_contacts_table_exists(self):
        """Verify contacts table exists with correct columns."""
        async with async_session() as session:
            # Query table info
            result = await session.execute(
                text("""
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_name = 'contacts'
                    ORDER BY ordinal_position
                """)
            )
            columns = {row[0]: row[1] for row in result.fetchall()}

            # Verify key columns exist
            assert 'id' in columns
            assert 'tenant_id' in columns
            assert 'email' in columns
            assert 'status' in columns
            assert 'consent_given' in columns
            assert 'created_at' in columns
            assert 'deleted_at' in columns

    async def test_campaigns_table_exists(self):
        """Verify campaigns table exists with correct columns."""
        async with async_session() as session:
            result = await session.execute(
                text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name = 'campaigns'
                """)
            )
            columns = {row[0] for row in result.fetchall()}

            assert 'id' in columns
            assert 'tenant_id' in columns
            assert 'name' in columns
            assert 'status' in columns
            assert 'template_id' in columns
            assert 'scheduled_at' in columns

    async def test_email_templates_table_exists(self):
        """Verify email_templates table exists."""
        async with async_session() as session:
            result = await session.execute(
                text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name = 'email_templates'
                """)
            )
            columns = {row[0] for row in result.fetchall()}

            assert 'id' in columns
            assert 'tenant_id' in columns
            assert 'name' in columns
            assert 'subject' in columns
            assert 'html_body' in columns
            assert 'is_active' in columns

    async def test_segments_table_exists(self):
        """Verify segments table exists."""
        async with async_session() as session:
            result = await session.execute(
                text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name = 'segments'
                """)
            )
            columns = {row[0] for row in result.fetchall()}

            assert 'id' in columns
            assert 'tenant_id' in columns
            assert 'segment_type' in columns
            assert 'rules' in columns

    async def test_email_send_logs_table_exists(self):
        """Verify email_send_logs table exists."""
        async with async_session() as session:
            result = await session.execute(
                text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name = 'email_send_logs'
                """)
            )
            columns = {row[0] for row in result.fetchall()}

            assert 'id' in columns
            assert 'tenant_id' in columns
            assert 'campaign_id' in columns
            assert 'contact_id' in columns
            assert 'to_email' in columns
            assert 'status' in columns
            assert 'idempotency_key' in columns

    async def test_indexes_created(self):
        """Verify important indexes were created."""
        async with async_session() as session:
            # Check for contacts index
            result = await session.execute(
                text("""
                    SELECT indexname
                    FROM pg_indexes
                    WHERE tablename = 'contacts'
                """)
            )
            indexes = {row[0] for row in result.fetchall()}
            
            assert any('tenant_email' in idx for idx in indexes), "uq_tenant_email index missing"
            assert any('status' in idx for idx in indexes), "status index missing"

    async def test_unique_constraints(self):
        """Verify unique constraints were created."""
        async with async_session() as session:
            # Check for unique constraint on contacts (tenant_id, email)
            result = await session.execute(
                text("""
                    SELECT constraint_name
                    FROM information_schema.constraint_column_usage
                    WHERE table_name = 'contacts'
                    AND constraint_name LIKE '%tenant_email%'
                """)
            )
            constraints = {row[0] for row in result.fetchall()}
            
            assert len(constraints) > 0, "Unique constraint on (tenant_id, email) missing"
