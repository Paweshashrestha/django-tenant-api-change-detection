# Project Structure

```
django-tenant-api-framework/
├── api_change/              # API Change Detection App
│   ├── admin.py            # Django admin configuration
│   ├── apps.py             # App configuration
│   ├── models.py           # APISchemaSnapshot, APIChangeNotification models
│   ├── services/           # Business logic
│   │   ├── api_change_detector_service.py  # Schema comparison & change detection
│   │   └── notification_service.py         # Telegram notifications
│   ├── views/              # API views
│   │   ├── changelog_views.py              # Changelog endpoint
│   │   └── spectacular_views.py           # Tenant-aware OpenAPI views
│   └── management/commands/
│       └── detect_api_changes.py          # Management command
│
├── tenant/                 # Multi-Tenant App
│   ├── admin.py            # Tenant admin
│   ├── models.py           # Client, Domain models
│   ├── middlewares.py      # Tenant routing & timezone middleware
│   ├── url_resolvers.py    # Dynamic tenant URL prefixing
│   └── management/commands/
│       └── (tenant creation commands)
│
├── core/                   # Core Django Configuration
│   ├── settings.py         # Django settings
│   ├── models.py           # BaseModel
│   ├── urls.py             # URL routing
│   ├── api.py              # API URL patterns
│   └── wsgi.py             # WSGI application
│
├── manage.py               # Django management script
├── pyproject.toml          # Dependencies & project config
├── README.md               # Project documentation
└── .gitignore             # Git ignore rules
```

## Key Features

### 1. Multi-Tenant Architecture
- **Subfolder routing**: `/r/{tenant_name}/api/v1/...`
- **Schema isolation**: Each tenant has separate database schema
- **Timezone support**: Per-tenant timezone configuration
- **Dynamic URL prefixing**: Automatic tenant prefix injection

### 2. API Change Detection
- **Automatic detection**: Compares OpenAPI schemas
- **Change tracking**: New, modified, removed, deprecated endpoints
- **Notifications**: Telegram integration for change alerts
- **Changelog API**: RESTful endpoint for frontend integration

### 3. Tenant-Aware Documentation
- **OpenAPI/Swagger**: drf-spectacular integration
- **Tenant prefix injection**: Automatic server URL generation
- **Multiple formats**: Swagger UI, ReDoc, JSON schema

## Technology Stack

- **Django 5.2**: Web framework
- **Django REST Framework**: API framework
- **django-tenants**: Multi-tenancy support
- **drf-spectacular**: OpenAPI schema generation
- **PostgreSQL**: Database with schema support
- **Python 3.12+**: Programming language

## Usage Examples

### Create Tenant
```python
from tenant.models import Client, Domain

client = Client.objects.create(
    schema_name="acme",
    name="Acme Corp",
    paid_until="2025-12-31",
    on_trial=False,
    timezone="America/New_York"
)

Domain.objects.create(
    domain="acme.example.com",
    tenant=client,
    is_primary=True
)
```

### Detect API Changes
```bash
python manage.py detect_api_changes
python manage.py detect_api_changes --notify
```

### Access API Docs
- Swagger: `http://localhost:8000/r/acme/api/v1/docs/`
- ReDoc: `http://localhost:8000/r/acme/api/v1/redoc/`
- Schema: `http://localhost:8000/r/acme/api/v1/schema/`
- Changelog: `http://localhost:8000/r/acme/api/v1/changelogs/`

