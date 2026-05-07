# Database Migration Guide

## Overview

We use **Alembic** for database schema versioning. All migrations are stored in `migrations/versions/`.

## Files

- `migrations/env.py` — Alembic environment (async SQLAlchemy setup)
- `migrations/alembic.ini` — Alembic configuration
- `migrations/script.py.mako` — Migration template
- `migrations/versions/` — Migration files (numbered: `001_initial.py`, `002_feature.py`, etc.)

## Current Migrations

| ID  | Revision    | Description                                                      | Status  |
| --- | ----------- | ---------------------------------------------------------------- | ------- |
| 1   | 001_initial | Create contacts, campaigns, templates, segments, email_send_logs | ✅ Ready |

## How to Run Migrations

### Before First Run

1. Ensure services are running:
```bash
docker compose up -d postgres redis
```

2. Wait for PostgreSQL to be ready:
```bash
docker compose exec postgres pg_isready -U user -d email_platform_dev
```

### Apply Migrations

```bash
# From project root
alembic upgrade head

# Or using the helper script
bash migrations/run_migrations.sh
```

### Check Migration Status

```bash
# View all applied migrations
alembic history

# Get current revision
alembic current
```

### Rollback (if needed)

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade 001_initial
```

## Creating New Migrations

### Option 1: Auto-generate (from model changes)

```bash
# Create migration from SQLAlchemy models
alembic revision --autogenerate -m "Add user_preferences column to contacts"

# Review the generated file in migrations/versions/
# Make sure the operations are correct

# Apply
alembic upgrade head
```

### Option 2: Manual migration

```bash
# Create empty migration
alembic revision -m "Custom schema change"

# Edit the file in migrations/versions/
# Add custom SQL operations in upgrade() and downgrade()

# Apply
alembic upgrade head
```

## Best Practices

1. **Always Review Generated Migrations**
   - Auto-generated migrations can miss nuances
   - Check the `upgrade()` and `downgrade()` functions

2. **Test Migrations**
   - Run migrations on a test database first
   - Verify with `pytest tests/integration/test_migrations.py`

3. **Keep Migrations Atomic**
   - One logical change per migration
   - Makes rollbacks and debugging easier

4. **Never Modify Applied Migrations**
   - Create a new migration for fixes
   - Alembic tracks applied migrations

5. **Idempotency**
   - Use `op.create_table(..., if_not_exists=True)` where appropriate
   - Handle column add/modify carefully

6. **Test Rollback**
   - Always test that downgrade() works
   - Ensure data integrity during downgrade

## Troubleshooting

### "OperationalError: can't execute UPDATE in a read-only transaction"

Likely running in read-only mode. Check:
- Database connection permissions
- PostgreSQL not in read-only mode
- Correct DATABASE_URL in .env

### "ModuleNotFoundError: No module named 'src'"

Add project root to Python path:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
alembic upgrade head
```

### "Target database is not up to date"

Alembic and database versions out of sync. Try:
```bash
alembic stamp head  # Mark as current (dangerous!)
# Or rollback and re-apply:
alembic downgrade 001_initial
alembic upgrade head
```

## Schema Overview

### Tables

1. **contacts** — Customer/prospect records
   - Indexes: tenant_id+email (unique), status, country_code, industry
   - Soft delete: deleted_at column

2. **email_templates** — Email message templates
   - Versioning support
   - Multi-language translations

3. **segments** — Contact groups/audiences
   - Static: manual contact selection
   - Dynamic: rule-based queries

4. **campaigns** — Email campaigns
   - Foreign key: template_id
   - Campaign statistics tracking

5. **email_send_logs** — Email delivery tracking (write-heavy, immutable)
   - Indexes: campaign_id, contact_id, status, created_at
   - Ready for table partitioning by month

## Performance Considerations

- **Partitioning**: `email_send_logs` is partitioned-ready on `created_at` for large volumes
- **Indexes**: Strategic indexes on frequently queried columns
- **Unique Constraints**: (tenant_id, email) prevents duplicates per tenant
- **JSON Fields**: Using JSONB for flexibility and querying

## Next Steps

1. ✅ Run migrations: `alembic upgrade head`
2. ✅ Verify schema: `pytest tests/integration/test_migrations.py`
3. Create initial API endpoints (next step)
4. Add seed data for testing
