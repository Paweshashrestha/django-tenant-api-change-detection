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

Detect and track API schema changes:

```bash
# Check for changes (no notifications)
python manage.py check_api

# Check and send Telegram notifications
python manage.py check_api --notify
```

**What Gets Detected:**
- New endpoints (GET, POST, PUT, DELETE, PATCH)
- Modified endpoints (parameter changes, response changes)
- Removed endpoints
- Deprecated endpoints

### API Documentation

Access interactive API documentation:

- **Swagger UI**: `http://{tenant}.localhost:8000/api/v1/docs/` (e.g., `http://demo.localhost:8000/api/v1/docs/`)
- **ReDoc**: `http://{tenant}.localhost:8000/api/v1/redoc/`
- **OpenAPI Schema**: `http://{tenant}.localhost:8000/api/v1/schema/`
- **Changelog**: `http://{tenant}.localhost:8000/api/v1/changelogs/`
- **Test Endpoint**: `http://localhost:8000/api/v1/test/` (for testing detection)

**Swagger UI Example (Tenant-Aware):**

The Swagger UI automatically detects the tenant from the domain/subdomain and displays tenant-specific API documentation with correct server URLs. Each tenant gets its own isolated API documentation.

![Swagger UI - Demo Tenant](images/tenant_swagger.png)

### Testing API Change Detection

1. Create initial snapshot:
   ```bash
   python manage.py check_api
   ```

2. Add or modify an API endpoint (e.g., use `/api/v1/test/`)

3. Run detection with notifications:
   ```bash
   python manage.py check_api --notify
   ```

4. Receive Telegram notification with detected changes

### Tenant Routing

The framework supports subdomain-based tenant routing:

```
Public: http://localhost:8000/api/v1/endpoint/
Tenant: http://{tenant}.localhost:8000/api/v1/endpoint/
Example: http://demo.localhost:8000/api/v1/docs/
```

Each tenant is accessed via its subdomain (e.g., `demo.localhost`, `test.localhost`).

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

**Automatic Notifications:**

The system automatically sends Telegram notifications for:
- **GitHub Events**: Push notifications, pull request updates
- **API Changes**: New endpoints, modifications, removals, deprecations
- **Detailed Info**: Commit details, endpoint changes, detection timestamps

**Notification Examples:**

![Push Notification](images/telegram1.png)

![API Change Detection](images/telegram2.png)

## API Changelog

The changelog endpoint (`/api/v1/changelogs/`) provides comprehensive version history and detected changes:

**Response Structure:**
```json
{
  "changelog": [{
    "version": "v1.2.0",
    "release_date": "2026-01-26",
    "status": "current",
    "changes": [{
      "type": "feature",
      "category": "api",
      "description": "New endpoint added",
      "endpoints": ["GET /api/v1/test/", "POST /api/v1/test/"]
    }, {
      "type": "change",
      "category": "api",
      "description": "Modified endpoint: response schema updated",
      "endpoints": ["GET /api/v1/users/"]
    }],
    "deprecations": [{
      "endpoint": "GET /api/v1/old-endpoint/",
      "operationId": "old_endpoint_retrieve"
    }],
    "breaking_changes": [{
      "endpoint": "DELETE /api/v1/removed/",
      "description": "Endpoint removed"
    }]
  }],
  "deprecation_policy": {
    "notice_period_days": 90,
    "sunset_header": "Sunset",
    "replacement_header": "Link"
  }
}
```

## GitHub Actions Integration

The framework includes automated workflows for CI/CD:

### Workflows

1. **Telegram Notifications** (`.github/workflows/telegram-notifications.yml`)
   - Sends notifications on push/PR events
   - Triggers on: `main`, `develop`, `apichange` branches

2. **API Change Detection** (`.github/workflows/api-change-detection.yml`)
   - Automatically detects API changes on code push
   - Supports production database integration
   - Uploads schema snapshots as artifacts

3. **CI Pipeline** (`.github/workflows/ci.yml`)
   - Runs linter on every push
   - Ensures code quality

**Setup:**
1. Go to Repository Settings → Environments → Create "ERP" environment
2. Add secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
3. Workflows will automatically run on push/PR events

## License

MIT License
