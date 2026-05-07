# skills.md — Email Automation & Customer Acquisition Platform

> **Version:** 1.0.0 | **Last Updated:** 2026-05-06 | **Status:** Active
>
> Bu dosya projenin "single source of truth"ıdır. Claude (veya herhangi bir AI coding agent) her oturumda bu dosyayı **önce okumak zorundadır.** Kod yazmadan, mimari değişiklik yapmadan veya yeni feature eklemeden önce bu dosyaya başvurulur.

---

## Versiyonlama & Güncelleme Protokolü

| Alan                 | Kural                                                                       |
| -------------------- | --------------------------------------------------------------------------- |
| Format               | `MAJOR.MINOR.PATCH` (SemVer)                                                |
| MAJOR                | Mimari değişiklikler, stack değişikliği, breaking changes                   |
| MINOR                | Yeni section ekleme, önemli karar güncellemesi                              |
| PATCH                | Typo düzeltme, küçük açıklama ekleme, örnek güncelleme                      |
| Güncelleme zamanı    | Her ADR yazıldığında, her Phase tamamlandığında, her büyük refactor sonrası |
| Güncelleme sorumlusu | AI agent her PR ile birlikte ilgili bölümü günceller; kullanıcı onaylar     |
| Changelog            | Bu dosyanın sonunda `## Changelog` bölümünde tutulur                        |

---

## Table of Contents

1. [Project Vision & Goals](#1-project-vision--goals)
2. [Architecture Decisions & Design Principles](#2-architecture-decisions--design-principles)
3. [Technology Stack Recommendations & Rationale](#3-technology-stack-recommendations--rationale)
4. [Coding Standards & Best Practices](#4-coding-standards--best-practices)
5. [Domain Models & Core Entities](#5-domain-models--core-entities)
6. [Feature Breakdown & Implementation Roadmap](#6-feature-breakdown--implementation-roadmap)
7. [Edge Cases, Challenges & Solutions](#7-edge-cases-challenges--solutions)
8. [Testing Strategy](#8-testing-strategy)
9. [Monitoring, Observability & Maintenance](#9-monitoring-observability--maintenance)
10. [AI Agent Interaction Rules](#10-ai-agent-interaction-rules)
11. [Legal & Ethical Guidelines](#11-legal--ethical-guidelines)
12. [Changelog](#12-changelog)

---

## 1. Project Vision & Goals

### 1.1 Kısa Tanım

Küçük-orta ölçekli işletmeler için tasarlanmış, potansiyel müşterileri otomatik keşfeden, segmente eden, kişiselleştirilmiş çok dilli e-postalar gönderen ve tüm kampanya sürecini takip eden bir **Email Automation & Customer Acquisition Platform**. Local geliştirme ortamında çalışabildiği gibi Linux VPS + Docker ortamında production'a taşınabilir.

### 1.2 Kısa Vadeli Hedefler (0–6 Ay)

- Mevcut e-posta listesini sisteme aktarma ve yönetme
- Kampanya oluşturma, taslak yazma ve gönderme
- Temel açılma / tıklama takibi
- Otomatik çeviri ile ikidilli (Ana Dil + English) mail gönderimi
- GDPR-compliant opt-out mekanizması
- Docker tabanlı tek-makine deployment

### 1.3 Uzun Vadeli Hedefler (6–18 Ay)

- Çoklu kaynaklardan (LinkedIn, Google, fuarlar, firma siteleri) otomatik müşteri keşfi
- ML tabanlı gönderim zamanlama optimizasyonu
- Gelişmiş segmentasyon ve davranışsal tetikleyiciler
- A/B testing motoru
- Çok kullanıcılı SaaS moda geçiş kapasitesi
- Webhook entegrasyonları (CRM, Slack, Zapier)

### 1.4 Success Metrics

| Metrik                    | Hedef                      | Ölçüm Yöntemi                   |
| ------------------------- | -------------------------- | ------------------------------- |
| Email deliverability rate | > 95%                      | ESP dashboard + bounce tracking |
| Spam complaint rate       | < 0.08%                    | ESP feedback loops              |
| Open rate                 | > 25% (cold), > 40% (warm) | Pixel tracking                  |
| Click-through rate        | > 3%                       | Link tracking                   |
| Translation accuracy      | > 95% (human eval sample)  | Periodic sampling               |
| Unsubscribe processing    | < 10 saniye                | Log monitoring                  |
| GDPR request response     | < 72 saat                  | Ticket system                   |
| System uptime             | > 99.5%                    | Health check monitoring         |
| Customer discovery / gün  | 50–200 verified leads      | Discovery job logs              |

---

## 2. Architecture Decisions & Design Principles

### 2.1 Mimari Yaklaşım: Modular Monolith → Modüler Servisler

**Karar:** Başlangıçta **Modular Monolith**, hazır olduğunda modülleri ayrı servislere çıkarılabilir şekilde tasarla.

**Neden Microservices değil?**
- Tek geliştirici veya küçük ekip için microservices overhead'i verimsizdir.
- Network latency, distributed tracing, service mesh kompleksliği erken aşamada değer üretmez.
- Modular monolith, sınırları net tutarsa ileride kolayca servisleştirilebilir.

**Neden tam monolith değil?**
- Discovery, Translation, Email Sending gibi modüllerin bağımsız scale edilmesi gerekecek.
- Her modül kendi klasöründe, kendi interface'i ile izole edilir.

```
[Modular Monolith - Phase 1]
┌─────────────────────────────────────────────┐
│              API Gateway (FastAPI)          │
├──────────┬──────────┬──────────┬────────────┤
│ Customer │ Campaign │Discovery │Translation │
│ Module   │ Module   │ Module   │ Module     │
├──────────┴──────────┴──────────┴────────────┤
│         Shared: DB, Cache, Queue, Events    │
└─────────────────────────────────────────────┘

[Phase 3+ - Ayrıştırılmış Servisler]
Discovery Worker  → ayrı container, scale edilebilir
Email Worker      → ayrı container, ESP entegrasyonu
Translation Cache → Redis + ayrı servis
```

### 2.2 Layered Architecture

Her modül içinde 4 katman zorunludur:

| Katman             | Sorumluluk                                     | Örnek                                            |
| ------------------ | ---------------------------------------------- | ------------------------------------------------ |
| **Presentation**   | HTTP endpoints, request/response serialization | FastAPI routers, Pydantic schemas                |
| **Application**    | Use case'ler, iş akışı orchestration           | `SendCampaignUseCase`, `DiscoverContactsUseCase` |
| **Domain**         | Business rules, entities, domain events        | `Campaign`, `Contact`, `EmailTemplate`           |
| **Infrastructure** | DB, cache, ESP, translation API, queue         | `PostgresContactRepo`, `SendGridAdapter`         |

**Kural:** Katmanlar yalnızca yukarıdan aşağıya bağımlı olabilir. Infrastructure, Domain'i import etmez — Domain, Infrastructure'ı bilmez.

### 2.3 Event-Driven Mimari

**Neden?** Email gönderimi, translation, discovery gibi işlemler asenkron ve yeniden denenebilir olmalıdır. Senkron HTTP chain kırılgandır.

**Kullanım Alanları:**
- `ContactDiscovered` → segmentation job tetikler
- `CampaignScheduled` → email worker queue'ya gönderir
- `EmailBounced` → contact status günceller
- `UnsubscribeReceived` → tüm listelerde işaretler
- `TranslationCompleted` → template cache'e yazar

**Implementasyon:** Redis Streams (Phase 1, basit) → RabbitMQ veya Kafka (Phase 3, yüksek hacim)

### 2.4 Data Flow Diyagramı

```
[Discovery Sources]         [User/Admin]
 Google, LinkedIn,           Web UI / API
 Fuar Siteleri
        │                        │
        ▼                        ▼
[Discovery Worker] ──────► [Customer DB (PostgreSQL)]
                                 │
                    ┌────────────┴──────────────┐
                    ▼                           ▼
            [Segmentation Engine]      [Campaign Manager]
                    │                           │
                    └────────────┬──────────────┘
                                 ▼
                      [Email Composition Engine]
                                 │
                    ┌────────────┴──────────────┐
                    ▼                           ▼
            [Translation API]         [Template Engine]
                    │                           │
                    └────────────┬──────────────┘
                                 ▼
                         [Email Queue (Redis)]
                                 │
                                 ▼
                         [Email Worker]
                                 │
                    ┌────────────┴──────────────┐
                    ▼                           ▼
               [ESP / SMTP]           [SendLog (PostgreSQL)]
                    │
                    ▼
             [Tracking Pixel / Link Redirect]
                    │
                    ▼
             [Analytics Engine]
```

**Güncelleme Kuralı:** Mimari değiştiğinde bu diyagram ve ilgili ADR aynı commit'te güncellenir.

### 2.5 Scalability & Future-Proofing

- **Stateless workers:** Her worker container'ı state tutmaz; tüm state DB veya cache'te.
- **Idempotency keys:** Her email gönderimi benzersiz `idempotency_key` taşır; retry'da duplicate gönderim olmaz.
- **Database sharding hazırlığı:** Contact tablosu `tenant_id` kolonu ile baştan tasarlanır (SaaS'a geçiş için).
- **Feature flags:** Yeni özellikler feature flag arkasına alınır (basit DB tablosu yeterli, Phase 1'de).
- **Configuration as code:** Tüm konfigürasyon environment variable veya config file'dan; hard-code yok.

---

## 3. Technology Stack Recommendations & Rationale

### 3.1 Backend

**Seçim: Python 3.12+ / FastAPI**

| Kriter                         | Python/FastAPI                 | Node.js/Express   |
| ------------------------------ | ------------------------------ | ----------------- |
| Data science / ML entegrasyonu | ✅ Doğal                        | ❌ Ek araç gerekir |
| Async support                  | ✅ asyncio                      | ✅ Native          |
| Email kütüphaneleri            | ✅ Zengin (smtplib, aiosmtplib) | ✅ Nodemailer      |
| Web scraping                   | ✅ Playwright, Scrapy, httpx    | ✅ Puppeteer       |
| Tip güvenliği                  | ✅ Pydantic v2                  | ✅ TypeScript      |
| Celery (task queue)            | ✅ Native                       | ❌ BullMQ gerekir  |
| Topluluk/ekosistem             | ✅ Büyük                        | ✅ Büyük           |

**Neden Python?** Scraping, NLP, translation, ML scheduling gibi alanlarda Python ekosistemi daha olgun. Pydantic v2 ile tip güvenliği Express/TypeScript seviyesine yaklaşmış.

**Core Kütüphaneler:**

```
fastapi>=0.111.0          # Web framework
uvicorn[standard]          # ASGI server
pydantic>=2.7.0            # Data validation
sqlalchemy>=2.0.0          # ORM (async)
alembic                    # DB migrations
celery[redis]>=5.3.0       # Task queue
redis>=5.0.0               # Cache + broker
httpx                      # Async HTTP client
playwright                 # Web scraping
beautifulsoup4             # HTML parsing
python-dotenv              # Config management
structlog                  # Structured logging
prometheus-fastapi-instrumentator  # Metrics
```

### 3.2 Database

**Seçim: PostgreSQL 16 (primary) + Redis 7 (cache/queue)**

**PostgreSQL — Neden?**
- JSONB desteği: Contact metadata, campaign config gibi yarı-yapılandırılmış veriler için.
- Full-text search: Contact ve campaign arama için ek Elasticsearch gerekmez (Phase 1).
- Row-level locking: Duplicate contact kontrolünde kritik.
- `pg_trgm` extension: Fuzzy name matching, duplicate detection.
- Güçlü ACID garantileri: Email gönderim logları, opt-out kayıtları kaybolmaz.

**Redis — Neden?**
- Celery broker olarak kullanımı kanıtlanmış.
- Translation cache: DeepL API maliyetini düşürür.
- Rate limit sayaçları: Sliding window için `INCR` + `EXPIRE`.
- Session store: Auth token'ları.
- Redis Streams: Basit event bus (Phase 1).

**Şema Kararları:**
- `contacts` tablosu: `tenant_id` (gelecek SaaS), `email` unique index, `consent_*` kolonları, soft delete.
- `email_send_logs`: Partition by month (yüksek hacimde performans için), write-once.
- `translation_cache`: `(source_text_hash, target_lang)` composite unique key.

### 3.3 Email Sending

**Karşılaştırma:**

| Çözüm                   | Aylık maliyet (50k email) | Deliverability             | Warming    | Self-host |
| ----------------------- | ------------------------- | -------------------------- | ---------- | --------- |
| **Amazon SES**          | ~$5                       | Yüksek                     | Manuel     | Hayır     |
| **SendGrid**            | ~$15                      | Yüksek                     | Yardımcı   | Hayır     |
| **Mailgun**             | ~$15                      | Yüksek                     | Yardımcı   | Hayır     |
| **Postmark**            | ~$15                      | Çok yüksek (transactional) | —          | Hayır     |
| **Self-hosted Postfix** | Sadece VPS                | Değişken                   | Tam manuel | Evet      |

**Öneri:**
- **Phase 1–2:** Amazon SES (düşük maliyet, yüksek deliverability, kolay API)
- **Phase 3+:** Multi-ESP stratejisi — SES + Mailgun fallback (ESP downtime'ına karşı)
- **Self-hosted Postfix:** Yalnızca çok yüksek hacim ve tam kontrol gerekiyorsa; warming, PTR, DKIM/SPF/DMARC yönetimi ciddi iş gücü ister.

**Zorunlu DNS Konfigürasyonu:**
- SPF: `v=spf1 include:amazonses.com ~all`
- DKIM: ESP tarafından sağlanan key (1024-bit minimum, 2048-bit önerilir)
- DMARC: `v=DMARC1; p=quarantine; rua=mailto:dmarc@domain.com; pct=100`
- BIMI: Phase 3'te (marka güveni için)

### 3.4 Translation

**Karşılaştırma:**

| Servis                   | Kalite | Hız       | Maliyet  | RTL Desteği | Self-host |
| ------------------------ | ------ | --------- | -------- | ----------- | --------- |
| **DeepL API**            | ⭐⭐⭐⭐⭐  | Hızlı     | Orta     | Kısıtlı     | Hayır     |
| **GPT-4o**               | ⭐⭐⭐⭐⭐  | Yavaş     | Yüksek   | ✅           | Hayır     |
| **Google Translate API** | ⭐⭐⭐⭐   | Çok hızlı | Düşük    | ✅           | Hayır     |
| **LibreTranslate**       | ⭐⭐⭐    | Orta      | Ücretsiz | Kısıtlı     | ✅         |

**Öneri:**
- **Birincil:** DeepL API (Avrupa müşterileri için mükemmel kalite, GDPR-friendly)
- **Fallback:** Google Translate API (kapsam genişliği için)
- **Kültürel uyarlama:** GPT-4o ile post-processing (yalnızca kritik pazarlar için, maliyet yönetimi)
- **Cache stratejisi:** Aynı kaynak metin + hedef dil kombinasyonu Redis'te 30 gün cache'lenir

**Implementasyon Notu:** Template'lerdeki personalization token'lar (`{{first_name}}`, `{{company}}`) translation'dan **önce** placeholder ile değiştirilir, sonra geri yerleştirilir. Aksi takdirde DeepL token'ları çevirir ve runtime'da değiştirilemez hale gelir.

### 3.5 Web Scraping & Customer Discovery

**Legal ve Etkin Yöntemler:**

| Kaynak             | Yöntem                                     | Hız   | Kalite     | Legal Risk  |
| ------------------ | ------------------------------------------ | ----- | ---------- | ----------- |
| **Google Search**  | SerpAPI (ücretli) veya googlesearch-python | Orta  | Yüksek     | Düşük (API) |
| **LinkedIn**       | LinkedIn Sales Navigator API (official)    | Yavaş | Çok yüksek | Düşük (API) |
| **Firma siteleri** | Playwright + BeautifulSoup                 | Yavaş | Değişken   | Orta        |
| **Hunter.io**      | Official API                               | Hızlı | Yüksek     | Düşük       |
| **Apollo.io**      | Official API                               | Hızlı | Çok yüksek | Düşük       |
| **Fuar siteleri**  | Playwright (robots.txt'e uyarak)           | Yavaş | Yüksek     | Orta        |
| **Clearbit**       | Official API                               | Hızlı | Yüksek     | Düşük       |

**Neden scraping yerine API önceliği?**
- ToS ihlali riski ve potansiyel yasal sorun
- Anti-bot mekanizmaları scraping'i güvenilmez yapar
- API'ler daha temiz, doğrulanmış data sağlar

**Scraping Yapılacaksa Zorunlu Kurallar:**
- `robots.txt` kontrolü mandatory, ihlal edilmez
- `User-Agent` ile kimlik beyanı
- İstek arası rastgele bekleme (2–8 sn)
- Rate limit: 1 domain'e max 10 istek/dakika
- Sadece kamuya açık sayfalar

### 3.6 Task Queue & Scheduler

**Seçim: Celery + Redis Broker + Celery Beat**

```python
# Kullanım örnekleri:
@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def send_campaign_batch(self, campaign_id: str, contact_ids: list[str]):
    ...

# Zamanlanmış görevler (Celery Beat):
CELERYBEAT_SCHEDULE = {
    'discovery-job': {
        'task': 'tasks.discovery.run_discovery',
        'schedule': crontab(hour=2, minute=0),  # Her gece 02:00
    },
    'bounce-sync': {
        'task': 'tasks.email.sync_bounces',
        'schedule': crontab(minute='*/15'),  # Her 15 dakika
    },
}
```

**Neden Celery?**
- Python ekosisteminde standart, olgun kütüphane
- Redis broker ile sıfır ek altyapı (zaten kullanıyoruz)
- Priority queue, rate limiting, retry mekanizmaları built-in
- Flower ile görsel monitoring

**Alternatif:** APScheduler (daha basit, tek süreç için yeterli — Phase 1'de başla, Celery'ye geç)

### 3.7 Authentication & Authorization

**Seçim: JWT + Role-based Access Control (RBAC)**

- **JWT:** Stateless, Docker-friendly; refresh token rotation ile güvenli
- **Roller:** `admin`, `campaign_manager`, `viewer`
- **Phase 2+:** OAuth2 (Google/GitHub SSO) eklenebilir
- Şifreler: `bcrypt` ile hash, cost factor 12
- API key'ler: Webhook ve harici entegrasyon için HMAC-SHA256

**Kütüphaneler:**
```
python-jose[cryptography]   # JWT
passlib[bcrypt]             # Password hashing
```

### 3.8 Docker & Production Deployment

**Docker Compose Servisleri (Phase 1):**

```yaml
services:
  api:          # FastAPI + uvicorn
  worker:       # Celery worker
  beat:         # Celery Beat scheduler
  flower:       # Celery monitoring
  postgres:     # PostgreSQL 16
  redis:        # Redis 7
  nginx:        # Reverse proxy + SSL termination
  mailhog:      # Dev ortamı email testing (prod'da yok)
```

**Production Deployment Checklist:**
- `.env` dosyası asla version control'e girmez
- Docker secrets veya HashiCorp Vault (Phase 2+) kullan
- `nginx` ile SSL (Let's Encrypt / Certbot)
- Health check endpoint: `GET /health` — DB ve Redis bağlantısını test eder
- Log rotation: Docker logging driver `json-file`, `max-size: 100m`
- Automatic restart: `restart: unless-stopped`
- Resource limits: Her container için `mem_limit`, `cpus` tanımla

---

## 4. Coding Standards & Best Practices

### 4.1 Folder Structure

```
email-platform/
├── .github/
│   └── workflows/          # CI/CD pipelines
├── docs/
│   ├── adr/                # Architecture Decision Records
│   │   └── 001-python-fastapi.md
│   └── diagrams/           # Data flow, ER diagramları
├── src/
│   ├── api/                # FastAPI routers (Presentation Layer)
│   │   ├── v1/
│   │   │   ├── contacts.py
│   │   │   ├── campaigns.py
│   │   │   └── ...
│   │   └── dependencies.py
│   ├── modules/            # İş modülleri
│   │   ├── contacts/
│   │   │   ├── domain/     # Entities, value objects, domain events
│   │   │   ├── application/ # Use cases
│   │   │   └── infrastructure/ # Repos, external adapters
│   │   ├── campaigns/
│   │   ├── discovery/
│   │   ├── translation/
│   │   └── email_sending/
│   ├── shared/             # Cross-cutting concerns
│   │   ├── config.py       # Settings (pydantic-settings)
│   │   ├── database.py     # SQLAlchemy engine, session factory
│   │   ├── cache.py        # Redis client
│   │   ├── events.py       # Event bus
│   │   ├── exceptions.py   # Custom exceptions
│   │   └── logging.py      # Structlog config
│   └── tasks/              # Celery task definitions
│       ├── email_tasks.py
│       ├── discovery_tasks.py
│       └── translation_tasks.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── migrations/             # Alembic migrations
├── docker/
│   ├── Dockerfile.api
│   ├── Dockerfile.worker
│   └── nginx.conf
├── docker-compose.yml
├── docker-compose.prod.yml
├── pyproject.toml
├── .env.example
└── skills.md               # Bu dosya
```

### 4.2 Naming Conventions

| Tür                       | Kural                    | Örnek                             |
| ------------------------- | ------------------------ | --------------------------------- |
| Python dosya/modül        | `snake_case`             | `email_sender.py`                 |
| Python sınıf              | `PascalCase`             | `EmailSendLog`                    |
| Python fonksiyon/değişken | `snake_case`             | `send_campaign_batch`             |
| Constant                  | `SCREAMING_SNAKE_CASE`   | `MAX_RETRY_COUNT = 3`             |
| DB tablo                  | `snake_case`, çoğul      | `contacts`, `email_send_logs`     |
| DB kolon                  | `snake_case`             | `created_at`, `last_contacted_at` |
| API endpoint              | `kebab-case`             | `/api/v1/email-templates`         |
| Docker service            | `kebab-case`             | `celery-worker`                   |
| Git branch                | `type/short-description` | `feat/campaign-segmentation`      |
| ADR dosya                 | `NNN-short-title.md`     | `001-python-fastapi.md`           |

### 4.3 Documentation

**Docstring standardı (Google style):**

```python
def send_campaign(campaign_id: UUID, dry_run: bool = False) -> CampaignSendResult:
    """Belirtilen kampanyayı gönderir.

    Kampanya kontaktlarını segmente eder, her biri için kişiselleştirilmiş
    ve çevrilmiş email oluşturur, ESP'ye iletir ve log kaydı tutar.

    Args:
        campaign_id: Gönderilecek kampanyanın UUID'si.
        dry_run: True ise email gönderilmez, sadece validasyon yapılır.

    Returns:
        CampaignSendResult: Gönderim özeti (başarı, başarısız, toplam sayı).

    Raises:
        CampaignNotFoundError: Kampanya bulunamadığında.
        CampaignAlreadySentError: Kampanya daha önce gönderildiyse.
        ESPError: Email servis sağlayıcısından hata alındığında.
    """
```

**ADR (Architecture Decision Record) Formatı:**

```markdown
# ADR-001: Python/FastAPI Backend Seçimi

## Status: Accepted

## Context
[Karar alınmasına yol açan bağlam ve sorun]

## Decision
[Alınan karar]

## Consequences
[Kararın olumlu ve olumsuz sonuçları]

## Alternatives Considered
[Değerlendirilen alternativler ve neden reddedildikleri]
```

**README zorunlu bölümleri:**
- Project overview
- Prerequisites
- Local development setup (step-by-step)
- Environment variables (açıklamalı `.env.example`)
- Running tests
- Deployment
- Contributing guide

### 4.4 Logging Strategy

**Yapılandırılmış loglama — structlog:**

```python
import structlog

log = structlog.get_logger()

# Her log satırında zorunlu context:
log.info(
    "email.sent",
    campaign_id=str(campaign_id),
    contact_id=str(contact_id),
    esp_message_id=response.message_id,
    duration_ms=elapsed,
)
```

**Log Level Politikası:**

| Level      | Kullanım                                                          |
| ---------- | ----------------------------------------------------------------- |
| `DEBUG`    | Geliştirme ortamı, ham veri, SQL sorguları                        |
| `INFO`     | Normal iş akışı olayları (email gönderildi, campaign başlatıldı)  |
| `WARNING`  | Beklenen ama izlenmesi gereken durumlar (retry, quota yaklaşıyor) |
| `ERROR`    | İşlem başarısız, kullanıcı etkilendi                              |
| `CRITICAL` | Sistem geneli sorun, acil müdahale gerekiyor                      |

**Zorunlu Kural:** Log satırlarına asla PII (ad, email, telefon) yazma. `contact_id` kullan, `email_address` değil.

### 4.5 Error Handling & Resilience

```python
# Custom exception hierarchy
class PlatformError(Exception):
    """Base exception"""

class DomainError(PlatformError):
    """Business rule ihlali"""

class ESPError(PlatformError):
    """Email servis sağlayıcı hatası"""
    def __init__(self, message: str, retryable: bool = True):
        self.retryable = retryable
        super().__init__(message)

class TranslationError(PlatformError):
    """Çeviri hatası"""
```

**Resilience Kalıpları:**

- **Retry with exponential backoff:** ESP hataları için 3 deneme, 5/25/125 sn bekleme
- **Circuit breaker:** ESP 5 dakikada 10+ hata verirse devre kesilir, fallback ESP'ye geçilir
- **Dead Letter Queue:** 3 retry sonrası başarısız görevler DLQ'ya taşınır, alarm tetiklenir
- **Timeout:** Her harici API çağrısı için explicit timeout (httpx: `timeout=30.0`)
- **Graceful degradation:** Translation servisi çöktüğünde kampanya sadece İngilizce gönderilir (uyarı ile)

### 4.6 Security

**Secrets Management:**

```bash
# Asla hard-code edilmez:
SECRET_KEY, DATABASE_URL, ESP_API_KEY, DEEPL_API_KEY

# .env dosyası → docker secret → vault (phase 2+)
# .env.example'da placeholder değerler, gerçek değer asla
```

**Input Sanitization:**
- Tüm kullanıcı girdisi Pydantic model'den geçer — validation otomatik
- Email içeriği HTML encode edilir, `{{ }}` token'lar whitelist ile sınırlı
- SQL injection: SQLAlchemy ORM parametrize query kullanır — raw SQL yasak

**Rate Limiting:**
- API endpoint başına: `slowapi` (FastAPI için `flask-limiter` muadili)
- Email gönderimi: ESP günlük/saatlik limit takibi Redis'te
- Discovery: Domain başına ve kaynak başına rate limit

**Email Header Güvenliği:**
- `Return-Path` ve `Reply-To` doğrulama
- DKIM imzalama zorunlu
- Açık redirect önleme: Tracking link'lerde redirect URL whitelist

### 4.7 Performance Best Practices

- **Async everywhere:** Tüm I/O işlemleri `async/await` — veritabanı (`asyncpg`), HTTP (`httpx`), cache (`aioredis`)
- **Bulk operations:** 100k kontakt için tek tek değil batch insert/update (SQLAlchemy `bulk_insert_mappings`)
- **N+1 query önleme:** SQLAlchemy `joinedload` / `selectinload` — ORM sorguları her PR'da review edilir
- **Pagination:** Tüm liste endpoint'leri cursor-based pagination (offset yerine — büyük tablolar için)
- **DB index'leri:** `contacts.email`, `contacts.status`, `email_send_logs.campaign_id`, `email_send_logs.sent_at` — migration'da açık belirtilir
- **Connection pooling:** SQLAlchemy pool size, overflow ve timeout production'da ayarlanır

### 4.8 Git Workflow

**Branch Stratejisi:**

```
main          ← Production (korumalı, direct push yasak)
develop       ← Integration branch
feat/xxx      ← Yeni özellik
fix/xxx       ← Bug fix
chore/xxx     ← Bakım, refactor
docs/xxx      ← Sadece dökümantasyon
```

**Commit Mesajı Standardı (Conventional Commits):**

```
<type>(<scope>): <kısa açıklama>

[Opsiyonel gövde]

[Opsiyonel footer: BREAKING CHANGE, Refs #issue]
```

```
feat(campaign): add A/B testing support for subject lines
fix(translation): prevent token mangling for RTL languages
chore(deps): upgrade celery to 5.4.0
docs(adr): add decision for multi-ESP strategy
```

**PR Kuralları:**
- Her PR tek bir feature veya fix — büyük PR'lar reddedilir
- PR açıklaması: "What", "Why", "How tested" bölümleri
- Test coverage düşüyorsa PR merge edilmez
- `skills.md` güncellemesi gerektiren değişikliklerde aynı PR'a eklenir

---

## 5. Domain Models & Core Entities

### 5.1 Contact (Müşteri / Kişi)

```python
class ContactStatus(str, Enum):
    ACTIVE = "active"
    UNSUBSCRIBED = "unsubscribed"
    BOUNCED = "bounced"
    COMPLAINED = "complained"
    GDPR_DELETED = "gdpr_deleted"

class ConsentSource(str, Enum):
    IMPORT = "import"           # Manuel import
    DISCOVERY = "discovery"     # Otomatik keşif
    SIGNUP_FORM = "signup_form" # Web formu
    API = "api"                 # API ile ekleme

class Contact:
    id: UUID
    tenant_id: UUID             # SaaS hazırlığı
    email: str                  # Unique per tenant, lowercase normalized
    first_name: str | None
    last_name: str | None
    company_name: str | None
    job_title: str | None
    
    # Lokasyon
    country_code: str | None    # ISO 3166-1 alpha-2
    continent: str | None
    preferred_language: str | None  # BCP-47 (tr, en, de, ar...)
    timezone: str | None        # IANA timezone (Europe/Istanbul)
    
    # Sınıflandırma
    industry: str | None
    company_size: str | None    # "1-10", "11-50", "51-200", "201-500", "500+"
    interests: list[str]        # Tag listesi
    
    # Durum ve uyumluluk
    status: ContactStatus
    consent_given: bool
    consent_source: ConsentSource
    consent_date: datetime | None
    consent_ip: str | None      # GDPR için
    
    # Keşif bilgisi
    discovery_source: str | None  # "linkedin", "google", "manual"
    discovery_url: str | None
    
    # CRM benzeri alanlar
    last_contacted_at: datetime | None
    last_opened_at: datetime | None
    last_clicked_at: datetime | None
    trade_shows: list[str]      # Katıldığı fuarlar
    notes: str | None
    custom_fields: dict         # JSONB — genişletilebilir
    
    # Sistem
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None  # Soft delete
```

### 5.2 Group / Segment

```python
class SegmentType(str, Enum):
    STATIC = "static"      # Manuel seçim, değişmez
    DYNAMIC = "dynamic"    # Kural tabanlı, her gönderimde yeniden hesaplanır

class Segment:
    id: UUID
    tenant_id: UUID
    name: str
    description: str | None
    segment_type: SegmentType
    
    # Static segment için
    contact_ids: list[UUID]  # Ara tablo (segment_contacts)
    
    # Dynamic segment için (JSON rule engine)
    rules: dict  # Örnek: {"and": [{"field": "country_code", "op": "in", "value": ["DE","AT"]}, ...]}
    
    # Metadata
    contact_count: int  # Cache, periyodik güncellenir
    created_at: datetime
    updated_at: datetime
```

**Segment Rule Örnekleri:**

```json
{
  "and": [
    {"field": "industry", "op": "eq", "value": "Manufacturing"},
    {"field": "country_code", "op": "in", "value": ["DE", "AT", "CH"]},
    {"field": "company_size", "op": "in", "value": ["51-200", "201-500"]},
    {"field": "last_contacted_at", "op": "gt", "value": "2025-01-01"},
    {"field": "status", "op": "eq", "value": "active"}
  ]
}
```

### 5.3 Campaign

```python
class CampaignStatus(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    SENDING = "sending"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class CampaignType(str, Enum):
    MARKETING = "marketing"
    NEW_PRODUCT = "new_product"
    REMINDER = "reminder"
    FOLLOW_UP = "follow_up"
    REENGAGEMENT = "reengagement"
    TRANSACTIONAL = "transactional"

class Campaign:
    id: UUID
    tenant_id: UUID
    name: str                    # İç isim
    campaign_type: CampaignType
    status: CampaignStatus
    
    # Hedef
    segment_ids: list[UUID]      # Birden fazla segment
    excluded_segment_ids: list[UUID]
    
    # İçerik
    template_id: UUID
    from_name: str
    from_email: str
    reply_to: str | None
    
    # Zamanlama
    scheduled_at: datetime | None
    send_timezone: str           # "UTC" veya IANA timezone
    
    # Kısıtlamalar
    daily_limit: int | None      # Kaç kişiye/gün
    respect_business_hours: bool
    business_hours_start: time   # 09:00
    business_hours_end: time     # 18:00
    
    # Takip
    total_contacts: int
    sent_count: int
    opened_count: int
    clicked_count: int
    bounced_count: int
    unsubscribed_count: int
    
    # Follow-up
    parent_campaign_id: UUID | None  # Follow-up zinciri
    follow_up_delay_days: int | None
    follow_up_condition: str | None  # "not_opened", "not_clicked"
    
    created_at: datetime
    updated_at: datetime
```

### 5.4 EmailTemplate

```python
class EmailTemplate:
    id: UUID
    tenant_id: UUID
    name: str
    description: str | None
    
    # İçerik (İngilizce kaynak)
    subject: str              # Personalization token'ları içerebilir
    preheader: str | None     # Email istemcilerinde preview text
    html_body: str            # Jinja2 template
    text_body: str            # Plain text fallback (zorunlu)
    
    # Desteklenen token'lar (whitelist)
    # {{first_name}}, {{last_name}}, {{company_name}}, {{industry}}
    # {{unsubscribe_url}}, {{view_in_browser_url}}
    
    # Çeviri
    available_translations: list[str]  # ["tr", "de", "fr"]
    
    # Versiyon
    version: int
    parent_template_id: UUID | None  # Versiyon zinciri
    is_active: bool
    
    created_at: datetime
    updated_at: datetime
```

### 5.5 EmailSendLog

```python
class DeliveryStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    OPENED = "opened"
    CLICKED = "clicked"
    BOUNCED_SOFT = "bounced_soft"
    BOUNCED_HARD = "bounced_hard"
    COMPLAINED = "complained"
    UNSUBSCRIBED = "unsubscribed"
    FAILED = "failed"

class EmailSendLog:
    id: UUID
    tenant_id: UUID
    campaign_id: UUID
    contact_id: UUID
    
    # Gönderim detayı
    from_email: str
    to_email: str              # Snapshot — contact değişse de log kalır
    subject: str               # Rendered, kişiselleştirilmiş
    language_sent: str         # "tr+en", "de+en", "en"
    idempotency_key: str       # Unique — retry'da duplicate önleme
    
    # ESP
    esp_provider: str          # "ses", "mailgun"
    esp_message_id: str | None
    
    # Durum
    status: DeliveryStatus
    
    # Zaman damgaları (WebHook + tracking)
    queued_at: datetime
    sent_at: datetime | None
    delivered_at: datetime | None
    first_opened_at: datetime | None
    last_opened_at: datetime | None
    open_count: int
    first_clicked_at: datetime | None
    clicked_urls: list[str]    # JSONB
    bounced_at: datetime | None
    bounce_type: str | None
    bounce_reason: str | None
    complained_at: datetime | None
    unsubscribed_at: datetime | None
    
    # Hata
    error_message: str | None
    retry_count: int
    
    created_at: datetime
    # NOT: Bu tablo güncellenmez, sadece INSERT. Status değişikliği yeni satır değil,
    # mevcut satırda UPDATE (ama audit log için EventStore pattern Phase 2'de düşünülebilir)
```

### 5.6 TranslationCache

```python
class TranslationCache:
    id: UUID
    source_text_hash: str    # SHA-256(source_text + target_lang)
    source_text: str         # Tam kaynak metin
    target_language: str     # BCP-47
    translated_text: str
    provider: str            # "deepl", "google", "gpt-4o"
    quality_score: float | None  # Human review sonrası
    
    hit_count: int           # Cache kullanım sayısı
    created_at: datetime
    expires_at: datetime     # 30 gün default
```

### 5.7 DiscoveryJob

```python
class DiscoveryJobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class DiscoveryJob:
    id: UUID
    tenant_id: UUID
    
    # Konfigürasyon
    source: str              # "linkedin", "google", "hunter_io", "website_scrape"
    search_criteria: dict    # JSONB: {"industry": "Manufacturing", "country": "DE", ...}
    max_contacts: int        # Keşfedilecek maksimum kişi sayısı
    
    # Durum
    status: DiscoveryJobStatus
    started_at: datetime | None
    completed_at: datetime | None
    
    # Sonuç
    discovered_count: int    # Toplam bulunan
    added_count: int         # Sisteme eklenen (duplicate olmayan)
    skipped_count: int       # Duplicate veya opt-out listesinde olan
    error_count: int
    
    # Log
    error_details: str | None
    result_summary: dict     # JSONB
    
    created_at: datetime
```

### 5.8 Diğer Yardımcı Entiteler

- **`UnsubscribeRecord`:** Global opt-out listesi. `email` + `unsubscribed_at` + `source_campaign_id`. GDPR gereği silinmez, sadece anonymize edilir.
- **`BounceList`:** Hard bounce kayıtları. `email` + `bounce_date` + `reason`. Bu adrese bir daha gönderim yapılmaz.
- **`DomainSuppression`:** Tüm domain'i bloke et (`@spam.com` gibi)
- **`AuditLog`:** Admin işlemleri için immutable log.
- **`FeatureFlag`:** Basit tablo: `key`, `enabled`, `config_json`.

---

## 6. Feature Breakdown & Implementation Roadmap

### Phase 1 — Foundation (Ay 1–2)

**Hedef:** Mevcut liste ile kampanya gönderebilir, temel takip yapılabilir sistem.

**MVP Tanımı:** CSV'den contact import et → kampanya oluştur → gönder → açılma raporunu gör.

| Feature             | Açıklama                                           | Bağımlılık            |
| ------------------- | -------------------------------------------------- | --------------------- |
| Contact CRUD        | Import (CSV), manuel ekleme, listeleme, filtreleme | DB                    |
| Segment (Static)    | Manuel grup oluşturma                              | Contact               |
| Email Template      | HTML + plain text, Jinja2, token'lar               | —                     |
| Campaign (Basic)    | Oluştur, zamanla, gönder                           | Template, Segment     |
| Translation (DeepL) | Tek dil çevirisi + bilingual gönderim              | Template, API         |
| Email Sending (SES) | Batch gönderim, rate limit uyumu                   | Campaign, Translation |
| Bounce Handling     | SES webhook → contact status güncelleme            | Email Sending         |
| Unsubscribe         | Her mailde link, tek tıkla opt-out                 | Email Sending         |
| Basic Analytics     | Gönderim raporu, açılma oranı                      | SendLog               |
| Docker Setup        | Local + VPS deploy                                 | Tüm servisler         |
| Auth (JWT)          | Login, admin rol                                   | —                     |

### Phase 2 — Automation (Ay 3–4)

**Hedef:** Davranış tabanlı gönderimler, gelişmiş segmentasyon.

| Feature             | Açıklama                                         | Bağımlılık           |
| ------------------- | ------------------------------------------------ | -------------------- |
| Dynamic Segment     | Rule-based, otomatik hesaplama                   | Contact, Rule Engine |
| Follow-up Campaigns | Açmayanlar/tıklamayanlar için otomatik follow-up | Campaign, Analytics  |
| Click Tracking      | Link redirect → tıklama kaydı                    | Email Sending        |
| A/B Testing (Basic) | Subject line testi, winner seçimi                | Campaign             |
| Campaign Scheduling | İş günü + timezone bazlı gönderim                | Campaign             |
| Multi-ESP Fallback  | SES başarısız → Mailgun                          | Email Sending        |
| Personalization++   | Sektöre özel cümle varyantları                   | Template             |
| Webhook Outgoing    | Açılma/tıklama event'lerini dışarıya bildir      | Analytics            |
| Admin Dashboard     | React/Next.js UI (temel)                         | API                  |

### Phase 3 — Discovery (Ay 5–6)

**Hedef:** Otomatik müşteri keşfi ve büyüme.

| Feature             | Açıklama                                      | Bağımlılık             |
| ------------------- | --------------------------------------------- | ---------------------- |
| Discovery Engine    | Hunter.io + Apollo.io API entegrasyonu        | DiscoveryJob           |
| Web Scraper         | Fuar siteleri, firma siteleri                 | Playwright, robots.txt |
| Duplicate Detection | Fuzzy match (email + company name)            | Contact, pg_trgm       |
| Contact Enrichment  | Clearbit / Apollo API ile data zenginleştirme | Contact                |
| Lead Scoring        | Kural tabanlı skor hesaplama                  | Contact, Campaign      |
| GDPR Tools          | Data export, right-to-be-forgotten workflow   | Contact, SendLog       |
| Translation Quality | GPT-4o post-processing kritik diller için     | Translation            |

### Phase 4 — Scale & SaaS (Ay 7+)

**Hedef:** Çok kiracılı yapı, yüksek hacim.

| Feature               | Açıklama                               | Bağımlılık       |
| --------------------- | -------------------------------------- | ---------------- |
| Multi-tenancy         | Tenant izolasyonu (Row-level security) | DB               |
| Advanced Analytics    | Funnel, cohort, LTV raporları          | SendLog, Contact |
| IP Warming Automation | Yeni IP için otomatik warm-up planı    | Email Sending    |
| CRM Integration       | Salesforce, HubSpot webhook sync       | API              |
| ML Scheduling         | Açılma zamanı tahmini (kişiye özel)    | Analytics, ML    |
| Self-hosted SMTP      | Postfix + Postscreen (isteğe bağlı)    | Infra            |

### Dependency Graph (Özet)

```
Auth → [Tüm özellikler]
DB + Cache → [Tüm özellikler]
Contact → Segment → Campaign → Translation → Email Sending → Analytics
Discovery → Contact
Template → Campaign
Analytics → Follow-up → Campaign
```

---

## 7. Edge Cases, Challenges & Solutions

### 7.1 Deliverability: Spam Klasörü & IP Reputation

**Problem:** Yeni IP'den bulk email göndermek → spam filtrelerine takılmak.

**Çözümler:**
- **IP Warming:** Günlük gönderim miktarını kademeli artır (Gün 1: 50, Gün 3: 200, Gün 7: 1000, Gün 14: 5000, Gün 30: 50.000+). Warm-up planı `DiscoveryJob` benzeri bir `WarmupSchedule` entity'si ile yönetilir.
- **List hygiene:** Her gönderimden önce hard bounce listesi kontrol edilir. Bounce rate > %5 → kampanya otomatik duraklatılır.
- **Engagement önceliği:** İlk gönderimde en aktif kontaktlardan başla (son 6 ayda açmış olanlar).
- **Unsubscribe oranı izleme:** > %0.5 ise içerik kalitesi review'ı tetiklenir.
- **Spam trap koruması:** Hunter.io email validation API ile her adres doğrulanır.
- **Google Postmaster Tools + Microsoft SNDS:** Reputation monitoring otomatize edilir.

### 7.2 Translation Kalitesi & Kültürel Uyarlama

**Problem:** Makine çevirisi resmi dilini iyi çevirebilir ama kültürel nüansları kaçırır.

**Çözümler:**
- **Glosary sistemi:** DeepL API glossary özelliği — ürün adları, brand terimleri çevrilmez.
- **Review workflow:** Her yeni dil pazarı için ilk kampanya human review'dan geçer.
- **Back-translation test:** `translate(translate(text, en→tr), tr→en)` karşılaştırması ile kalite skoru hesaplanır.
- **Kültürel uyarı kuralları:** Alman müşterilere informal "du" yerine formal "Sie" zorunluluğu gibi kurallar `TranslationRule` tablosunda tutulur.
- **Template varyantları:** Yüksek dönüşümlü pazarlar için manuel olarak yazılmış varyantlar otomatik çeviriye tercih edilir.

### 7.3 RTL Diller (Arapça, İbranice, Farsça)

**Problem:** HTML email'de RTL düzeni ve özel karakter seti.

**Çözümler:**
- Email template'inde `dir` attribute dinamik olarak ayarlanır:
  ```html
  <html dir="{{text_direction}}">
  <!-- RTL diller için: dir="rtl" -->
  ```
- Bilingual mail'de RTL bölüm için ayrı `<div dir="rtl">` wrapper
- Font: Noto Sans Arabic, Tahoma (tüm büyük email istemcilerinde desteklenir)
- Test: Outlook, Gmail, Apple Mail'de RTL rendering testi (Litmus/Email on Acid)
- Subject line: RTL karakterler bazı istemcilerde yanlış sıralanabilir — her zaman test et

### 7.4 Duplicate Contact Yönetimi

**Problem:** Aynı kişi farklı kaynaklardan farklı bilgilerle eklenebilir.

**Çözümler:**
- **Birincil key:** `email` (normalize: lowercase, trim)
- **Fuzzy duplicate detection:** `pg_trgm` ile `(first_name + last_name + company_name)` benzerlik skoru > %85 → manuel review kuyruğu
- **Merge stratejisi:** Önce en güncel, sonra en kapsamlı veri kazanır. Merge log'u tutulur.
- **Import sırasında:** CSV import'ta duplicate email'ler raporlanır, otomatik skip veya update seçeneği
- **Discovery sonrası:** Yeni keşfedilen kontakt mevcut ile eşleşirse sadece eksik alanlar güncellenir

### 7.5 Opt-out / Unsubscribe Mekanizmaları

**Problem:** GDPR ve CAN-SPAM gereği her e-posta gönderiminde unsubscribe seçeneği zorunlu ve anında işlenmelidir.

**Çözümler:**
- **Her email'de:** Benzersiz, imzalı unsubscribe URL: `https://platform/unsub/{signed_token}`
- **Token içeriği:** `contact_id + campaign_id + expiry` — HMAC-SHA256 imzalı, taklit edilemez
- **Global vs campaign unsub:** Kullanıcı "tüm listelerden çık" veya "yalnızca bu kampanyadan çık" seçebilir
- **List-Unsubscribe header:** RFC 8058 uyumlu `List-Unsubscribe-Post` header — Gmail/Outlook one-click unsub için zorunlu
- **İşlenme süresi:** Unsubscribe webhook alındığında anlık işleme, max 10 sn
- **`UnsubscribeRecord` tablosu:** Silinmez — aynı kişiye yanlışlıkla yeniden email gönderimini önler
- **Import sırasında:** CSV import'ta mevcut unsub listesi ile çakışma kontrolü

### 7.6 Rate Limiting (API + ESP)

**Problem:** ESP günlük limitleri, API çağrı limitleri ve kendi API'mize gelen aşırı istek.

**Çözümler:**

**ESP Rate Limit:**
```python
# Redis sliding window rate limiter
# Amazon SES: 14 email/saniye (default, artırılabilir)
async def check_esp_rate_limit(esp: str) -> bool:
    key = f"esp:rate:{esp}:{int(time.time())}"
    count = await redis.incr(key)
    await redis.expire(key, 1)
    return count <= ESP_RATE_LIMITS[esp]
```

**API Rate Limit (slowapi):**
```python
@limiter.limit("100/minute")
async def create_campaign(request: Request, ...):
    ...
```

**Celery Concurrency Kontrolü:**
- `campaign_send` task'ı için özel queue, max concurrency = 5 worker
- Her worker saniyede max ESP limitini geçmeyecek şekilde throttle

### 7.7 Large Volume Sending (100k+ Kontakt)

**Problem:** Tek seferde 100k email göndermek memory ve zaman sorunlarına yol açar.

**Çözümler:**
- **Micro-batching:** Kampanya 500'lük batch'lere bölünür → her batch ayrı Celery task
- **Streaming cursor:** Contact listesi veritabanından streaming cursor ile çekilir (`yield_per(500)`) — tüm liste memory'e alınmaz
- **Progress tracking:** Her batch tamamlandığında `Campaign.sent_count` atomik olarak güncellenir (`UPDATE ... SET sent_count = sent_count + 500`)
- **Pausing/resuming:** Kampanya duraklatılabilir — Celery task `REVOKE` + son batch ID saklanır
- **Daily limit:** Kampanya `daily_limit` parametresi ile kontrol edilir — bir günde max N kişi
- **Parallel workers:** Farklı ESP account'ları kullanılarak paralel gönderim (Phase 3)

### 7.8 Personalization Token Güvenliği

**Problem:** Template injection veya XSS saldırısı.

**Çözümler:**
- **Whitelist:** Yalnızca tanımlı token'lar kabul edilir: `{{first_name}}`, `{{company_name}}` vs.
- **Jinja2 sandboxed environment:** `SandboxedEnvironment` kullanılır — Python kodu çalıştırılamaz
- **HTML escaping:** Token değerleri HTML context'e yerleştirilmeden önce `html.escape()` uygulanır
- **Max length:** Her token değeri max 500 karakter — truncate edilir
- **Audit:** Her rendered email'in SHA-256 hash'i log'a yazılır (içerik değişmedi mi kontrolü için)

### 7.9 Web Scraping: Legal & Anti-bot

**Problem:** Robots.txt ihlali hukuki sorun yaratır; anti-bot sistemleri scraping'i engeller.

**Çözümler:**
- **robots.txt parser:** Her scraping görevinden önce `robotparser` kontrolü — `DISALLOW` varsa atla
- **Headless browser:** Playwright (JS-rendered sayfalar için)
- **Residential proxy:** Gerekirse rotating proxy (Phase 3 — maliyet/fayda değerlendirmesi ile)
- **Rate limiting:** Domain başına max 10 istek/dakika, random delay (2–8 sn)
- **ToS okuma politikası:** Hedef sitenin ToS'u `DiscoveryJob` konfigürasyonunda onaylanmış olmalı
- **Tercih:** API'ler her zaman scraping'e tercih edilir

### 7.10 Timezone & İş Günü Hesaplama

**Problem:** "Salı 10:00'da gönder" — hangi timezone? Alıcının mı, göndericinin mi?

**Çözümler:**
- **Kontakt timezone:** `contacts.timezone` IANA formatında saklanır
- **Gönderim zamanı:** Alıcının local time'ına göre hesaplanır
- **İş günü kontrolü:** Python `holidays` kütüphanesi ile ülke bazlı resmi tatil kontrolü
- **Fallback:** Timezone bilinmiyorsa kontakt ülkesine göre varsayılan atanır; ülke de bilinmiyorsa UTC
- **DST (yaz saati):** `pytz` / `zoneinfo` kullanılır — her hesaplamada DST otomatik

### 7.11 Retry Mechanisms & Idempotency

**Problem:** Network hataları veya ESP geçici kesintilerinde aynı email iki kez gönderilmemeli.

**Çözümler:**
- **Idempotency key:** `SHA-256(campaign_id + contact_id)` — her gönderimde benzersiz, değişmez
- **ESP idempotency:** Amazon SES `ClientToken`, Mailgun `X-Mailgun-Variables` benzeri header
- **DB kontrolü:** Göndermeden önce `SELECT 1 FROM email_send_logs WHERE idempotency_key = ?`
- **Celery retry:** `max_retries=3`, `default_retry_delay=300` (5 dk), exponential backoff
- **Task acknowledgment:** `acks_late=True` — task başarıyla tamamlanana kadar queue'da kalır

### 7.12 Analytics Aggregation Performansı

**Problem:** 1M+ send log satırı ile dashboard sorguları yavaşlar.

**Çözümler:**
- **Materialized views:** Günlük agregasyon PostgreSQL materialized view ile — her gece refresh
- **Partitioning:** `email_send_logs` tablosu ay bazlı partition (`PARTITION BY RANGE (sent_at)`)
- **Pre-aggregation:** Campaign tamamlandığında summary istatistikler `campaigns` tablosuna yazılır
- **Read replica:** Raporlama sorguları read replica'ya yönlendirilir (Phase 3)
- **Index stratejisi:** `(campaign_id, status)`, `(contact_id, sent_at)` composite index

### 7.13 GDPR Right-to-be-Forgotten

**Problem:** Kullanıcı tüm verilerinin silinmesini talep etti — ama bazı veriler log bütünlüğü için gerekli.

**Çözüm — Anonymization (silme değil):**

```python
async def process_gdpr_deletion(contact_id: UUID):
    # 1. Contact tablosu: PII alanları anonimize edilir
    await db.execute(
        "UPDATE contacts SET email=gen_random_uuid()::text || '@deleted.invalid', "
        "first_name='[deleted]', last_name='[deleted]', ... "
        "WHERE id = :id",
        {"id": contact_id}
    )
    
    # 2. EmailSendLog: email_address anonimize, içerik tutulur (analytics için)
    await db.execute(
        "UPDATE email_send_logs SET to_email='[deleted]' WHERE contact_id = :id",
        {"id": contact_id}
    )
    
    # 3. UnsubscribeRecord: email anonimize edilir AMA kayıt tutulur
    # (Aynı kişiye yeniden mail gönderilmemesi için)
    
    # 4. Audit log'a yazılır
    await write_audit_log("gdpr_deletion", contact_id, requester_id)
    
    # 5. 72 saat içinde tamamlanmalı — SLA tracking
```

---

## 8. Testing Strategy

### 8.1 Test Piramidi

```
        /\
       /E2E\         Az sayıda, kritik akışlar
      /──────\
     /Integr. \      Orta sayıda, modüller arası
    /──────────\
   /   Unit     \    Çok sayıda, hızlı, izole
  ──────────────────
```

### 8.2 Unit Testing

**Araç:** `pytest` + `pytest-asyncio` + `pytest-mock`

**Kapsam zorunluluğu:** Min %80 line coverage (CI'da enforce edilir)

**Nelerin unit test edilmesi gerekir:**
- Tüm domain logic (segment rule değerlendirme, personalization rendering)
- Translation token koruması
- Idempotency key üretimi
- Rate limit hesaplamaları
- Bounce type sınıflandırması
- Unsubscribe URL imzalama/doğrulama

```python
# Örnek: Translation token koruması
def test_translation_preserves_tokens():
    template = "Hello {{first_name}}, welcome to {{company_name}}!"
    result = translation_service.translate_with_token_protection(template, "tr")
    assert "{{first_name}}" in result
    assert "{{company_name}}" in result
```

### 8.3 Integration Testing

**Araç:** `pytest` + `testcontainers` (gerçek PostgreSQL ve Redis container'ları)

**Kapsam:**
- API endpoint'leri (FastAPI test client)
- Repository katmanı — gerçek DB'ye karşı
- Celery task'ları — Redis ile
- ESP adapter (mock ESP server veya sandbox mode)

```python
# Örnek: Contact repository integration test
async def test_create_contact_prevents_duplicate_email(db_session):
    await contact_repo.create(email="test@example.com", ...)
    with pytest.raises(DuplicateContactError):
        await contact_repo.create(email="TEST@EXAMPLE.COM", ...)  # Case-insensitive
```

### 8.4 E2E Testing

**Araç:** `pytest` + Playwright (UI için) veya `httpx` (API için)

**Kritik akışlar:**
1. Contact import → Segment oluşturma → Campaign gönderme → Açılma kaydı
2. Unsubscribe linki → Opt-out → Aynı adrese tekrar gönderim denemesi → Bloke
3. GDPR silme isteği → Anonimizasyon → Data export kontrolü
4. Bounce webhook → Contact status güncelleme → Bounce listesi

### 8.5 Email Testing

**Local dev:**
- **MailHog:** SMTP sunucu + web UI, gönderilen email'leri yakalar — `docker-compose.yml`'de tanımlı
- **Integration:** `EMAIL_BACKEND=mailhog` env variable ile test modu

**HTML rendering testing:**
- **Litmus** veya **Email on Acid:** Gerçek email istemcilerinde (Gmail, Outlook, Apple Mail, mobile) rendering kontrolü
- Minimum test matrisi: Gmail Web, Gmail Mobile (iOS/Android), Outlook 2019+, Apple Mail, Samsung Mail

**Deliverability testing:**
- **Mail-tester.com:** Spam skoru kontrolü
- **GlockApps:** Inbox/spam oranı testi

### 8.6 Load Testing

**Araç:** `locust` veya `k6`

**Senaryolar:**
- 1000 eş zamanlı API isteği — response time < 200ms
- 10k email/saat gönderim yükü altında worker stabilitesi
- Discovery job + campaign gönderim eş zamanlı çalışması

### 8.7 Property-Based Testing

**Araç:** `hypothesis`

**Kullanım alanları:**
- Email address normalization (herhangi bir geçerli email → lowercase + trim)
- Template rendering (herhangi bir token değeri → XSS/injection yok)
- Rate limit hesaplama (herhangi bir zaman dilimi → limit aşılmaz)

```python
from hypothesis import given, strategies as st

@given(email=st.emails())
def test_email_normalization_idempotent(email):
    normalized = normalize_email(email)
    assert normalize_email(normalized) == normalized
```

---

## 9. Monitoring, Observability & Maintenance

### 9.1 Logging

- **Format:** JSON (structlog) — tüm log satırları makine tarafından parse edilebilir
- **Zorunlu alanlar:** `timestamp`, `level`, `event`, `service`, `trace_id`
- **PII yasağı:** Log satırlarına email adresi, isim, IP yazılmaz — yalnızca ID'ler
- **Retention:** Production'da 30 gün (S3/Loki'ye archive)
- **Local:** Docker logging driver → dosya, log rotation

### 9.2 Metrics (Prometheus + Grafana)

**Temel metrikler:**

| Metrik                             | Tür       | Açıklama                    |
| ---------------------------------- | --------- | --------------------------- |
| `emails_sent_total`                | Counter   | ESP'ye gönderilen toplam    |
| `emails_delivered_total`           | Counter   | Delivered webhook ile teyit |
| `emails_bounced_total`             | Counter   | `{type="hard/soft"}` label  |
| `translation_api_duration_seconds` | Histogram | API yanıt süresi            |
| `celery_task_duration_seconds`     | Histogram | Task işlem süresi           |
| `celery_queue_length`              | Gauge     | Bekleyen task sayısı        |
| `discovery_contacts_found_total`   | Counter   | Kaynak bazlı                |
| `esp_rate_limit_hits_total`        | Counter   | Rate limit aşımları         |

**Dashboard'lar:**
1. Campaign Overview — gönderim, açılma, tıklama oranları
2. Email Infrastructure — ESP sağlık, bounce rate, queue length
3. Discovery — günlük keşif, kaynak bazlı kalite
4. System Health — CPU, memory, DB connection pool, Redis memory

### 9.3 Distributed Tracing

- **Araç:** OpenTelemetry + Jaeger (Phase 2)
- **Phase 1:** Her istek için `trace_id` üret, tüm log satırlarına ekle
- **Kritik akış:** Campaign gönderimi → translation → ESP → webhook → analytics zinciri trace edilebilir

### 9.4 Alerting

| Alert               | Eşik          | Kanal                |
| ------------------- | ------------- | -------------------- |
| Bounce rate         | > %5          | Email + Slack        |
| Spam complaint rate | > %0.08       | Email + Slack (ACIL) |
| ESP error rate      | > %1          | Slack                |
| Celery queue length | > 10000       | Slack                |
| DB connection pool  | > %80 dolu    | Slack                |
| Disk usage          | > %80         | Email                |
| Failed GDPR request | Herhangi biri | Email (compliance)   |

**Araç:** Grafana Alerting veya PagerDuty (Phase 3)

### 9.5 Backup & Recovery

- **PostgreSQL:** `pg_dump` günlük, S3/Backblaze B2'ye upload, 30 gün retention
- **Redis:** RDB snapshot + AOF, günlük snapshot S3'e
- **Recovery test:** Ayda bir `restore` testi — backup'ın gerçekten çalıştığı doğrulanır
- **RTO (Recovery Time Objective):** < 4 saat
- **RPO (Recovery Point Objective):** < 24 saat (günlük backup ile)
- **Docker volumes:** Named volume — container silinse bile data kalır

### 9.6 Database Migration Stratejisi

- **Araç:** Alembic
- **Kural:** Her migration geri alınabilir (downgrade script zorunlu)
- **Büyük tablolar için:** Zero-downtime migration pattern — önce kolon ekle (nullable), data doldur, sonra constraint ekle
- **Migration naming:** `{timestamp}_{description}.py` — `20260101_120000_add_contact_timezone.py`
- **Test:** Her migration CI'da test DB'ye karşı çalıştırılır

---

## 10. AI Agent Interaction Rules

> Bu bölüm Claude veya başka bir AI coding agent'ın bu proje üzerinde çalışırken uyması **zorunlu** kuralları içerir. Her oturumun başında okunur.

### 10.1 Oturum Başlangıç Protokolü

**Her yeni oturumda (sırayla):**

1. `skills.md`'nin tamamını oku — özetleme, tüm bölümleri gözden geçir
2. Mevcut fazı belirle (Phase 1/2/3/4) — `docs/adr/` ve son commit mesajlarına bak
3. Kullanıcının isteğini mevcut mimari ve teknoloji stack'i çerçevesinde değerlendir
4. Eğer istek bir **önceki karara** ters düşüyorsa, önce bunu kullanıcıya bildir, onay al

### 10.2 Yeni Feature İsteği Protokolü

Kullanıcı yeni bir özellik istediğinde **şu sırayla** ilerle:

```
1. [ANALIZ] Bu feature hangi Domain Model'i etkiliyor?
2. [UYUMLULUK] Mevcut layered architecture'a uyuyor mu?
3. [BAĞIMLILIK] Hangi mevcut feature'lara bağımlı? Henüz var mı?
4. [ETKİ] DB migration gerekiyor mu? API değişikliği var mı?
5. [ONAY] Kullanıcıya kısa analiz sun, devam etmesi için onay iste
6. [UYGULAMA] Onay alındıktan sonra incremental adımlarla uygula
7. [DOKÜMAN] skills.md ve ilgili ADR'yi güncelle
```

**Büyük PR yasağı:** 500+ satır değişiklik gerektiren işler birden fazla PR'a bölünür. Her PR tek bir konuya odaklanır.

### 10.3 Kod Yazma Kuralları

- **Test önce (TDD tercih):** Yeni fonksiyon yazılmadan önce test case'i yaz
- **Type hints zorunlu:** Tüm fonksiyon parametreleri ve dönüş değerleri type-annotated
- **Docstring zorunlu:** Public fonksiyon ve class'lar için Google style docstring
- **Import order:** `isort` standardı — stdlib → third-party → local
- **Formatting:** `black` + `ruff` (linting) — CI'da kontrol edilir
- **Güvenlik:** Yeni harici API entegrasyonu eklendiğinde secret rotation prosedürü belirlenir

### 10.4 Değişiklik Öncesi ADR Zorunluluğu

Aşağıdaki durumlar **yeni ADR** gerektirir:

- Teknoloji stack'i değişikliği (yeni kütüphane, ESP değişimi)
- Mimari pattern değişikliği
- DB schema'da büyük değişiklik (tablo ekleme, kolon silme)
- Güvenlik politikası değişikliği
- Yeni harici servis entegrasyonu

ADR şablonu: `docs/adr/NNN-{kısa-başlık}.md` — format Section 4.3'te.

### 10.5 Kullanıcı Onayı Gereken Durumlar

Aşağıdaki adımlarda kod yazmadan önce **kullanıcı onayı zorunludur:**

| Durum                                      | Neden                  |
| ------------------------------------------ | ---------------------- |
| DB migration (özellikle production'da)     | Geri alınamaz olabilir |
| ESP değişikliği                            | Deliverability riski   |
| GDPR ilgili değişiklik                     | Hukuki sorumluluk      |
| Authentication/authorization değişikliği   | Güvenlik riski         |
| Rate limit parametrelerinin değiştirilmesi | ESP hesap riski        |
| Yeni harici API bağlantısı                 | Maliyet ve güvenlik    |
| `skills.md` major section değişikliği      | Proje yönü             |

### 10.6 Dokümantasyon Güncelleme Kuralı

**Her PR'da şunlar kontrol edilir:**

- [ ] Yeni endpoint eklendiğinde API dökümantasyonu güncellendi
- [ ] Yeni entity eklendiğinde Section 5 güncellendi
- [ ] Yeni harici servis eklendiğinde Section 3 güncellendi
- [ ] Yeni risk bulunduğunda Section 7 güncellendi
- [ ] Phase tamamlandığında Section 6'daki status güncellendi
- [ ] `skills.md` version numarası (PATCH en az) artırıldı

### 10.7 Hata Durumu Protokolü

Beklenmedik bir hata veya belirsizlik ile karşılaşıldığında:

1. **Kodu çalıştırmayı durdur**
2. Sorunu açık bir şekilde kullanıcıya bildir
3. En az 2 alternatif çözüm sun (trade-off'larla birlikte)
4. Kullanıcı seçim yaptıktan sonra devam et
5. Seçimi ADR'ye yaz (önemliyse)

### 10.8 Over-engineering Uyarısı

> **Kural:** Mevcut Phase'in ihtiyacı olmayan karmaşıklığı ekleme.

Örnekler:
- Phase 1'de Kafka kurma (Redis yeterli)
- Phase 1'de Kubernetes (Docker Compose yeterli)
- Phase 1'de ML model eğitimi (kural bazlı yeterli)
- Phase 1'de GraphQL (REST yeterli)

**Test:** "Bu şu anda değer üretiyor mu, yoksa ileride ihtiyaç duyacağız diye mi ekliyoruz?" — Cevap "ileride" ise, ekleme.

---

## 11. Legal & Ethical Guidelines

### 11.1 Email Yasaları Özeti

| Yasa                        | Kapsam                       | Kritik Gereksinimler                                                              |
| --------------------------- | ---------------------------- | --------------------------------------------------------------------------------- |
| **GDPR** (AB)               | AB'deki alıcılar             | Explicit consent, veri işleme amacı, erişim/silme hakkı, 72 saat breach bildirimi |
| **ePrivacy Directive** (AB) | Elektronik iletişim          | B2C'de opt-in zorunlu, B2B'de legitimate interest mümkün                          |
| **CAN-SPAM** (ABD)          | ABD merkezli gönderici/alıcı | Opt-out mekanizması, fiziksel adres, yanıltıcı subject yasak                      |
| **CASL** (Kanada)           | Kanada alıcıları             | Express veya implied consent, 10 gün içinde opt-out işleme                        |
| **KVKK** (Türkiye)          | Türkiye alıcıları            | GDPR benzeri, Kişisel Verileri Koruma Kurulu bildirimi                            |
| **PECR** (İngiltere)        | UK sonrası GDPR              | GDPR UK versiyonu                                                                 |

**Uygulama Kısayolu:** "En kısıtlayıcı yasa" prensibini uygula — GDPR standartlarına uy, çoğu yasayı karşılar.

### 11.2 Consent Yönetimi

**Consent kayıt zorunluluğu (her contact için):**
- Onayın verildiği tarih ve saat
- Onay mekanizması (form, import, API)
- Onay metni (hangi versiyon form/politika)
- IP adresi (web form ise)
- Onayı veren kişi (import ise operatör bilgisi)

**B2B Legitimate Interest (dikkatli kullan):**
- Gerçek iş ilgisi olmalı (ürün/hizmet ile direkt bağlantı)
- "Meşru menfaat" değerlendirmesi her kampanya için ayrıca yapılır
- Opt-out her zaman mümkün olmalı
- Kişisel veri minimizasyonu uygulanır

**Kesinlikle yasak:**
- Pre-ticked consent checkbox'ları
- Satın alınan listeler (consent kanıtlanamaz)
- Misleading double opt-in süreçleri

### 11.3 Zorunlu Email Elementleri

Her gönderilen email'de şunlar bulunmalıdır:

- Gönderenin gerçek kimliği (from name + email)
- Fiziksel posta adresi (CAN-SPAM, GDPR)
- Açık ve kolayca bulunan unsubscribe linki
- "Tanıtım/ticari" nitelikte olduğu belirtilmeli (yanıltıcı subject yasak)
- Türkçe gönderimde KVKK uyarısı (isteğe bağlı ama önerilen)

### 11.4 Web Scraping Etik Kuralları

**Zorunlular:**
- `robots.txt` kontrolü ve uyumu — ihlal hukuki sorun
- ToS okuma ve analiz — verinin kullanımına izin var mı?
- Rate limiting — sunucuyu yormama
- Sadece kamuya açık veri

**Yasaklar:**
- Giriş gerektiren sayfaların içeriği (hesap bilgisi kullanarak)
- Cloudflare veya reCAPTCHA bypass
- Kişisel verilerin izinsiz toplanması (GDPR ihlali)
- Telif hakkıyla korunan içeriğin kopyalanması

**Tavsiye edilenler:**
- Official API'leri tercih et (LinkedIn Sales Navigator, Hunter.io, Apollo.io)
- Her scraping kaynağı için `DiscoveryJob.source` ve hukuki dayanak belgelenir
- Scraping faaliyetleri ayrı log'da tutulur (denetim için)

### 11.5 Veri Güvenliği Gereksinimleri

- **Şifreleme at-rest:** PostgreSQL ve dosya sistemi şifrelemesi (LUKS veya provider-managed)
- **Şifreleme in-transit:** TLS 1.2+ zorunlu (HTTP → HTTPS redirect, SMTP STARTTLS)
- **Access logging:** Tüm admin erişimleri `AuditLog`'a yazılır
- **Breach response:** Veri ihlali tespit edildiğinde 72 saat içinde GDPR otoritesine bildirim protokolü hazır olmalı
- **Data retention:** Her veri tipi için maksimum saklama süresi tanımlanır ve uygulanır

### 11.6 Suppression List Yönetimi

Aşağıdaki adresler **asla** email almamalıdır:

- Hard bounce kayıtlı adresler
- Spam şikayeti yapanlar
- Global unsubscribe listesindekiler
- Role-based adresler (`abuse@`, `postmaster@`, `noreply@`) — dikkatli olun
- GDPR silme talebi yapanlar (anonymize edilmiş bile olsa)

Bu kontrol her gönderimden önce multi-layer yapılır:
1. Application katmanında (Contact.status kontrolü)
2. Worker katmanında (Redis suppression cache)
3. ESP katmanında (ESP'nin kendi suppression list'i)

---

## 12. Changelog

| Version | Tarih      | Değişiklik                              | Yazar   |
| ------- | ---------- | --------------------------------------- | ------- |
| 1.0.0   | 2026-05-06 | İlk versiyon — tüm bölümler oluşturuldu | Initial |

---

> **Hatırlatma:** Bu dosyayı güncel tutmak projenin sağlığı kadar önemlidir. Eski ve yanlış dökümantasyon, güncel olmayan dökümantasyondan daha kötüdür. Emin olmadığın bir bölümü güncellemek yerine "needs review" işareti koy ve kullanıcıya bildir.