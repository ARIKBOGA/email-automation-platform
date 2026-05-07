# Email Automation & Customer Acquisition Platform

**Version:** 0.1.0 | **Status:** Phase 0 - Foundation

A modern, scalable email automation platform designed for SMBs. Send personalized, multi-lingual campaigns to customers, track engagement, and automate follow-ups.

## 🎯 Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose
- `uv` package manager (or pip)

### Setup (Local Development)

#### 1. Clone and Install Dependencies

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e ".[dev]"
```

#### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings (for now, defaults are fine for local dev)
```

#### 3. Start Services with Docker Compose

```bash
# Start all services in development mode
docker-compose up -d

# OR with specific services (if you want to run API locally)
docker-compose up -d postgres redis mailhog

# View logs
docker-compose logs -f api
```

#### 4. Initialize Database

```bash
# Run migrations (when available)
# alembic upgrade head

# For now, tables are created on app startup
```

#### 5. Run FastAPI Application

**Option A: Via Docker**
```bash
docker-compose up -d api
```

**Option B: Locally (with services running in Docker)**
```bash
# Make sure postgres and redis are running in Docker
python -m uvicorn src.main:app --reload
```

#### 6. Check Health

```bash
# API health check
curl http://localhost:8000/health

# API docs
open http://localhost:8000/docs
```

### Services

| Service | Port | Purpose |
|---------|------|---------|
| **FastAPI API** | 8000 | Main application |
| **PostgreSQL** | 5432 | Database |
| **Redis** | 6379 | Cache & Message Broker |
| **Mailhog** | 8025 | Email testing (dev only) |
| **Flower** | 5555 | Celery monitoring (optional) |

## 📁 Project Structure

```
email-platform/
├── src/
│   ├── main.py                 # FastAPI app
│   ├── api/
│   │   └── v1/
│   │       └── health.py       # Health checks
│   ├── modules/                # Business modules (future)
│   ├── shared/
│   │   ├── config.py           # Settings
│   │   ├── database.py         # SQLAlchemy setup
│   │   ├── cache.py            # Redis client
│   │   ├── logging.py          # Logging config
│   │   └── exceptions.py       # Custom exceptions
│   └── tasks/
│       └── celery_app.py       # Celery config
├── tests/                      # Test suite
├── migrations/                 # Alembic DB migrations
├── docker/                     # Docker files
├── docker-compose.yml
├── pyproject.toml
├── .env.example
└── README.md
```

## 🔧 Development

### Code Quality

```bash
# Format code
black src tests

# Lint
ruff check src tests --fix

# Type checking
mypy src

# All checks
black src tests && ruff check src tests --fix && mypy src
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Specific test file
pytest tests/unit/test_health.py

# With markers
pytest -m unit      # Only unit tests
pytest -m integration # Only integration tests
```

### Database

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Celery Tasks

```bash
# Monitor tasks (via Flower)
open http://localhost:5555

# Run worker directly
celery -A src.tasks.celery_app worker --loglevel=info

# Run scheduler
celery -A src.tasks.celery_app beat --loglevel=info
```

## 📝 Environment Variables

See `.env.example` for all available configuration options. Key variables:

- `ENVIRONMENT`: `development`, `staging`, `production`
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `DEEPL_API_KEY`: Translation service (optional in Phase 0)
- `AWS_ACCESS_KEY_ID`: For SES email sending (optional)

## 🚀 Deployment

### Docker Compose (Production)

```bash
# Build images
docker-compose build

# Start with production settings
docker-compose -f docker-compose.yml up -d

# View logs
docker-compose logs -f api worker
```

### Health Checks

All services include health checks:

```bash
# API
curl http://localhost:8000/health

# Readiness (for load balancers)
curl http://localhost:8000/health/ready
```

## 📚 Documentation

- **Skills & Architecture**: See [Skillls.md](Skillls.md)
- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **Architecture Decisions**: See `docs/adr/`

## 🤝 Contributing

1. Create feature branch: `git checkout -b feat/my-feature`
2. Make changes and commit: `git commit -m "feat: description"`
3. Push and create PR
4. Ensure tests pass and code quality checks pass

See [Skillls.md](Skillls.md) for detailed coding standards.

## 📋 Roadmap

### Phase 0 ✅ (Current)
- [x] Project skeleton
- [x] Docker setup
- [x] FastAPI + health checks
- [x] Database connection (SQLAlchemy)
- [x] Cache setup (Redis)
- [x] Celery configuration
- [ ] Basic tests
- [ ] Initial Alembic migrations

### Phase 1 (Next)
- [ ] Contact CRUD endpoints
- [ ] Campaign management
- [ ] Email templates
- [ ] Basic email sending (SES)
- [ ] Bounce handling
- [ ] Simple analytics

### Phase 2+
- [ ] Dynamic segmentation
- [ ] Translation service
- [ ] Web scraping for discovery
- [ ] A/B testing
- [ ] Advanced analytics
- [ ] Multi-tenant SaaS

## 📄 License

MIT License - See LICENSE file for details

## ❓ Questions?

Refer to [Skillls.md](Skillls.md) for architectural decisions and best practices.
