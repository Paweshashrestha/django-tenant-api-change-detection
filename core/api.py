from django.http import JsonResponse
from django.urls import path

from api_change.views.changelog_views import APIChangelogView
from api_change.views.spectacular_views import (
    TenantAwareSpectacularJSONAPIView,
    TenantAwareSpectacularRedocView,
    TenantAwareSpectacularSwaggerView,
)
from api_change.views.test_views import TestAPIView


def api_v1_root(request):
    """Root endpoint for API v1."""
    return JsonResponse(
        {
            "version": "v1",
            "name": "Multi-Tenant API",
            "endpoints": {
                "docs": {
                    "swagger": "/api/v1/docs/",
                    "redoc": "/api/v1/redoc/",
                    "schema": "/api/v1/schema/",
                },
                "changelog": "/api/v1/changelogs/",
                "test": "/api/v1/test/",
            },
        }
    )


docs = [
    path("api/v1/", api_v1_root, name="api-v1-root"),
    path("api/v1/schema/", TenantAwareSpectacularJSONAPIView.as_view(), name="schema"),
    path(
        "api/v1/docs/", TenantAwareSpectacularSwaggerView.as_view(), name="swagger-ui"
    ),
    path("api/v1/redoc/", TenantAwareSpectacularRedocView.as_view(), name="redoc"),
    path("api/v1/changelogs/", APIChangelogView.as_view(), name="api-changelog"),
    path("api/v1/test/", TestAPIView.as_view(), name="test-api"),
]

api_v1 = docs

