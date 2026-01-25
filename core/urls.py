from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

from core.api import api_v1


def health(request):
    return JsonResponse({"health": "ok"})


def root(request):
    return JsonResponse(
        {
            "name": "Django Multi-Tenant API Framework",
            "version": "0.1.0",
            "endpoints": {
                "health": "/health/",
                "admin": "/admin/",
                "api_docs": {
                    "swagger": "/api/v1/docs/",
                    "redoc": "/api/v1/redoc/",
                    "schema": "/api/v1/schema/",
                    "changelog": "/api/v1/changelogs/",
                },
                "tenant_api": "{tenant_subdomain}.localhost/api/v1/",
            },
            "message": "Use tenant-specific subdomains: {tenant_subdomain}.localhost/api/v1/",
        }
    )


urlpatterns = [
    path("", root, name="root"),
    path("health/", health, name="health"),
    path("admin/", admin.site.urls),
]

urlpatterns += api_v1

