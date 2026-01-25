# Django Multi-Tenant API Framework

Production-ready Django framework with **multi-tenant architecture**, **automatic API change detection**, and **tenant-aware OpenAPI documentation**.

## Features

- **Multi-Tenant Architecture**: Subfolder routing (`/r/{tenant_name}/`), schema isolation, tenant-aware middleware
- **API Change Detection**: Automatic schema change tracking, Telegram notifications, changelog endpoint
- **OpenAPI Documentation**: Tenant-aware Swagger/ReDoc with automatic server URL generation

## Requirements

- Python 3.12+, PostgreSQL 12+, Django 5.2
- Django REST Framework, django-tenants, drf-spectacular

## Quick Start

```bash
# Install dependencies
make install
# or: uv sync

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run migrations
make migrate

# Create tenant
make tenant TENANT=tenant1 DOMAIN=tenant1.example.com
```

### Makefile Commands

```bash
make install          # Install dependencies
make migrate          # Run migrations
make tenant           # Create tenant (TENANT=name DOMAIN=domain)
make check-api        # Check API changes
make check-api-notify # Check API changes with notifications
make lint             # Run linter
make format           # Format code
make run              # Run development server
make clean            # Clean cache files
```

## Usage

### Check API Changes

```bash
python manage.py check_api
python manage.py check_api --notify  # With Telegram notifications
```

### API Documentation

- Swagger UI: `http://localhost:8000/r/{tenant}/api/v1/docs/`
- ReDoc: `http://localhost:8000/r/{tenant}/api/v1/redoc/`
- Schema: `http://localhost:8000/r/{tenant}/api/v1/schema/`
- Changelog: `http://localhost:8000/r/{tenant}/api/v1/changelogs/`

### Tenant Routing

```
Public: /api/v1/endpoint/
Tenant: /r/{tenant_name}/api/v1/endpoint/
```

## Configuration

### Settings (`core/settings.py`)

```python
TENANT_MODEL = "tenant.Client"
TENANT_DOMAIN_MODEL = "tenant.Domain"
TENANT_SUBFOLDER_PREFIX = "r"
```

### Telegram Notifications

Set in `.env`:
```
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

## API Changelog

The changelog endpoint provides version history and detected changes:

```json
{
  "changelog": [{
    "version": "v1",
    "release_date": "2025-01-15",
    "status": "current",
    "changes": [{
      "type": "feature",
      "description": "New endpoint added",
      "endpoints": ["POST /api/v1/users/"]
    }]
  }]
}
```

## License

MIT License
