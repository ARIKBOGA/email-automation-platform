# Alembic Migrations

This directory contains database migrations using Alembic.

## Creating a Migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description of change"

# Or manually create migration
alembic revision -m "description of change"
```

## Running Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1

# View migration history
alembic history
```

## Notes

- Migrations are run on application startup
- Always review auto-generated migrations before applying
- Keep migrations simple and atomic
