#!/bin/bash
# Migration helper script

set -e

echo "🔄 Running database migrations..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found! Create it from .env.example"
    exit 1
fi

# Load environment
export $(cat .env | grep -v '#' | xargs)

# Run migrations
echo "📦 Applying Alembic migrations..."
alembic upgrade head

echo "✅ Migrations completed successfully!"
echo ""
echo "📊 Checking migration history:"
alembic history

echo ""
echo "✨ Database schema is ready!"
