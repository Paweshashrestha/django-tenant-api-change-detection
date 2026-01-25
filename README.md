# Django Multi-Tenant API Framework

A production-ready Django framework featuring **multi-tenant architecture**, **automatic API change detection**, and **tenant-aware OpenAPI documentation** using drf-spectacular.

## 🚀 Features

### 1. **Multi-Tenant Architecture**
- Subfolder-based tenant routing (`/r/{tenant_name}/`)
- Automatic schema isolation per tenant
- Tenant-aware middleware for timezone and URL routing
- Shared and tenant-specific database schemas

### 2. **API Change Detection**
- Automatic detection of API schema changes
- Tracks new, modified, removed, and deprecated endpoints
- Telegram notifications for API changes
- Changelog endpoint for frontend integration
- Management command for scheduled change detection

### 3. **Tenant-Aware API Documentation**
- OpenAPI/Swagger documentation with tenant prefix injection
- Automatic server URL generation per tenant
- Support for Swagger UI and ReDoc
- Schema versioning and change tracking

## 📋 Requirements

- Python 3.12+
- PostgreSQL 12+
- Django 5.2
- Django REST Framework
- django-tenants
- drf-spectacular

## 🛠️ Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd django-tenant-api-framework
```

2. **Install dependencies**
```bash
uv sync
# or
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your database and settings
```

4. **Run migrations**
```bash
python manage.py migrate_schemas --shared
python manage.py migrate_schemas --tenant
```

5. **Create a tenant**
```bash
python manage.py create_tenant --schema=tenant1 --domain=tenant1.example.com
```

## 📖 Usage

### API Change Detection

Run the management command to detect API changes:

```bash
python manage.py detect_api_changes
```

With Telegram notifications:

```bash
python manage.py detect_api_changes --notify
```

### API Documentation

Access the API documentation:
- **Swagger UI**: `http://localhost:8000/r/{tenant}/api/v1/docs/`
- **ReDoc**: `http://localhost:8000/r/{tenant}/api/v1/redoc/`
- **OpenAPI Schema**: `http://localhost:8000/r/{tenant}/api/v1/schema/`
- **Changelog**: `http://localhost:8000/r/{tenant}/api/v1/changelogs/`

### Tenant Routing

All API endpoints are automatically prefixed with the tenant subfolder:

```
Public: /api/v1/endpoint/
Tenant: /r/{tenant_name}/api/v1/endpoint/
```

## 🏗️ Architecture

```
django-tenant-api-framework/
├── core/              # Core Django settings and utilities
├── tenant/            # Multi-tenant models and middleware
├── api_change/        # API change detection and tracking
└── manage.py          # Django management script
```

### Key Components

- **Tenant Models**: `Client` and `Domain` models for tenant management
- **Tenant Middleware**: Subfolder routing and timezone handling
- **API Change Detector**: Compares OpenAPI schemas and detects changes
- **Spectacular Views**: Tenant-aware OpenAPI documentation views

## 🔧 Configuration

### Settings

Key settings in `core/settings.py`:

```python
TENANT_MODEL = "tenant.Client"
TENANT_DOMAIN_MODEL = "tenant.Domain"
TENANT_SUBFOLDER_PREFIX = "r"

SPECTACULAR_SETTINGS = {
    "POSTPROCESSING_HOOKS": [
        "api_change.views.spectacular_views.postprocess_schema_tenant_prefix"
    ],
}
```

### Telegram Notifications

Configure Telegram bot for API change notifications:

```python
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"
```

## 📝 API Changelog

The framework automatically tracks API changes and provides a changelog endpoint:

```json
{
  "changelog": [
    {
      "version": "v1",
      "release_date": "2025-01-15",
      "status": "current",
      "changes": [
        {
          "type": "feature",
          "category": "api",
          "description": "New endpoint added",
          "endpoints": ["POST /api/v1/users/"]
        }
      ],
      "deprecations": [],
      "breaking_changes": []
    }
  ]
}
```

## 🧪 Testing

```bash
pytest
```

## 📄 License

MIT License

## 👤 Author

Built for showcasing multi-tenant Django architecture and API change detection capabilities.

## 🔗 Related Projects

- [django-tenants](https://github.com/django-tenants/django-tenants)
- [drf-spectacular](https://github.com/tfranzel/drf-spectacular)
- [Django REST Framework](https://www.django-rest-framework.org/)

