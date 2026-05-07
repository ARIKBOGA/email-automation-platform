"""Initial migration: create contacts, campaigns, templates, segments, and email_send_logs tables

Revision ID: 001_initial
Revises: 
Create Date: 2026-05-07 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create initial database schema."""
    
    # Create contacts table
    op.create_table(
        'contacts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('first_name', sa.String(100), nullable=True),
        sa.Column('last_name', sa.String(100), nullable=True),
        sa.Column('company_name', sa.String(255), nullable=True),
        sa.Column('job_title', sa.String(100), nullable=True),
        sa.Column('country_code', sa.String(2), nullable=True),
        sa.Column('continent', sa.String(20), nullable=True),
        sa.Column('preferred_language', sa.String(5), nullable=True),
        sa.Column('timezone', sa.String(50), nullable=True),
        sa.Column('industry', sa.String(100), nullable=True),
        sa.Column('company_size', sa.String(20), nullable=True),
        sa.Column('interests', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('status', sa.String(20), nullable=False, server_default='active'),
        sa.Column('consent_given', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('consent_source', sa.String(20), nullable=True),
        sa.Column('consent_date', sa.DateTime(), nullable=True),
        sa.Column('consent_ip', sa.String(45), nullable=True),
        sa.Column('discovery_source', sa.String(50), nullable=True),
        sa.Column('discovery_url', sa.String(500), nullable=True),
        sa.Column('last_contacted_at', sa.DateTime(), nullable=True),
        sa.Column('last_opened_at', sa.DateTime(), nullable=True),
        sa.Column('last_clicked_at', sa.DateTime(), nullable=True),
        sa.Column('trade_shows', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('notes', sa.String(1000), nullable=True),
        sa.Column('custom_fields', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), onupdate=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(), nullable=True),
    )
    op.create_unique_constraint('uq_tenant_email', 'contacts', ['tenant_id', 'email'])
    op.create_index('idx_tenant_email', 'contacts', ['tenant_id', 'email'], unique=True)
    op.create_index('idx_tenant_status', 'contacts', ['tenant_id', 'status'])
    op.create_index('idx_tenant_country', 'contacts', ['tenant_id', 'country_code'])
    op.create_index('idx_tenant_industry', 'contacts', ['tenant_id', 'industry'])
    op.create_index('idx_created_at', 'contacts', ['created_at'])
    op.create_index('idx_last_contacted', 'contacts', ['last_contacted_at'])
    op.create_index('idx_contacts_id', 'contacts', ['id'])
    op.create_index('idx_contacts_email', 'contacts', ['email'])
    op.create_index('idx_contacts_tenant_id', 'contacts', ['tenant_id'])

    # Create email_templates table
    op.create_table(
        'email_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.String(500), nullable=True),
        sa.Column('subject', sa.String(255), nullable=False),
        sa.Column('preheader', sa.String(255), nullable=True),
        sa.Column('html_body', sa.Text(), nullable=False),
        sa.Column('text_body', sa.Text(), nullable=False),
        sa.Column('allowed_tokens', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('available_translations', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('parent_template_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), onupdate=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )
    op.create_index('idx_email_templates_id', 'email_templates', ['id'])
    op.create_index('idx_email_templates_tenant_id', 'email_templates', ['tenant_id'])
    op.create_index('idx_tenant_name', 'email_templates', ['tenant_id', 'name'])
    op.create_index('idx_tenant_active', 'email_templates', ['tenant_id', 'is_active'])

    # Create segments table
    op.create_table(
        'segments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.String(500), nullable=True),
        sa.Column('segment_type', sa.String(20), nullable=False, server_default='static'),
        sa.Column('rules', postgresql.JSON(), nullable=True),
        sa.Column('contact_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('last_calculated_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), onupdate=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )
    op.create_index('idx_segments_id', 'segments', ['id'])
    op.create_index('idx_segments_tenant_id', 'segments', ['tenant_id'])
    op.create_index('idx_tenant_type', 'segments', ['tenant_id', 'segment_type'])

    # Create campaigns table
    op.create_table(
        'campaigns',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('campaign_type', sa.String(50), nullable=False, server_default='marketing'),
        sa.Column('status', sa.String(20), nullable=False, server_default='draft'),
        sa.Column('from_name', sa.String(255), nullable=False),
        sa.Column('from_email', sa.String(255), nullable=False),
        sa.Column('reply_to', sa.String(255), nullable=True),
        sa.Column('template_id', postgresql.UUID(as_uuid=True), nullable=False, index=True),
        sa.Column('segment_ids', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('excluded_segment_ids', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('scheduled_at', sa.DateTime(), nullable=True),
        sa.Column('send_timezone', sa.String(50), nullable=False, server_default='UTC'),
        sa.Column('daily_limit', sa.Integer(), nullable=True),
        sa.Column('respect_business_hours', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('business_hours_start', sa.Time(), nullable=True),
        sa.Column('business_hours_end', sa.Time(), nullable=True),
        sa.Column('total_contacts', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('sent_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('opened_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('clicked_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('bounced_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('unsubscribed_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('parent_campaign_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('follow_up_delay_days', sa.Integer(), nullable=True),
        sa.Column('follow_up_condition', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), onupdate=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['template_id'], ['email_templates.id'], ),
    )
    op.create_index('idx_campaigns_id', 'campaigns', ['id'])
    op.create_index('idx_campaigns_tenant_id', 'campaigns', ['tenant_id'])
    op.create_index('idx_tenant_status', 'campaigns', ['tenant_id', 'status'])
    op.create_index('idx_scheduled_at', 'campaigns', ['scheduled_at'])
    op.create_index('idx_created_at', 'campaigns', ['created_at'])

    # Create email_send_logs table
    op.create_table(
        'email_send_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('campaign_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('contact_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('from_email', sa.String(255), nullable=False),
        sa.Column('to_email', sa.String(255), nullable=False),
        sa.Column('subject', sa.String(255), nullable=False),
        sa.Column('language_sent', sa.String(10), nullable=False),
        sa.Column('idempotency_key', sa.String(255), nullable=False, unique=True),
        sa.Column('esp_provider', sa.String(50), nullable=False),
        sa.Column('esp_message_id', sa.String(255), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='queued'),
        sa.Column('queued_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('sent_at', sa.DateTime(), nullable=True),
        sa.Column('delivered_at', sa.DateTime(), nullable=True),
        sa.Column('first_opened_at', sa.DateTime(), nullable=True),
        sa.Column('last_opened_at', sa.DateTime(), nullable=True),
        sa.Column('open_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('first_clicked_at', sa.DateTime(), nullable=True),
        sa.Column('clicked_urls', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('bounced_at', sa.DateTime(), nullable=True),
        sa.Column('bounce_type', sa.String(20), nullable=True),
        sa.Column('bounce_reason', sa.String(500), nullable=True),
        sa.Column('complained_at', sa.DateTime(), nullable=True),
        sa.Column('unsubscribed_at', sa.DateTime(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('retry_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('metadata', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )
    op.create_index('idx_email_send_logs_id', 'email_send_logs', ['id'])
    op.create_index('idx_tenant_campaign_sent', 'email_send_logs', ['tenant_id', 'campaign_id', 'sent_at'])
    op.create_index('idx_tenant_contact', 'email_send_logs', ['tenant_id', 'contact_id'])
    op.create_index('idx_status_created', 'email_send_logs', ['status', 'created_at'])
    op.create_index('idx_bounced_at', 'email_send_logs', ['bounced_at'])
    op.create_index('idx_opened_at', 'email_send_logs', ['last_opened_at'])
    op.create_index('idx_email_send_logs_tenant_id', 'email_send_logs', ['tenant_id'])
    op.create_index('idx_email_send_logs_campaign_id', 'email_send_logs', ['campaign_id'])
    op.create_index('idx_email_send_logs_contact_id', 'email_send_logs', ['contact_id'])
    op.create_index('idx_email_send_logs_to_email', 'email_send_logs', ['to_email'])
    op.create_index('idx_email_send_logs_esp_message_id', 'email_send_logs', ['esp_message_id'])
    op.create_index('idx_email_send_logs_idempotency_key', 'email_send_logs', ['idempotency_key'])
    op.create_index('idx_email_send_logs_created_at', 'email_send_logs', ['created_at'])


def downgrade() -> None:
    """Drop all tables created in upgrade."""
    op.drop_table('email_send_logs')
    op.drop_table('campaigns')
    op.drop_table('segments')
    op.drop_table('email_templates')
    op.drop_table('contacts')
