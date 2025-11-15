from __future__ import annotations

from typing import Any

from django.conf import settings
from django.http import HttpRequest
from drf_spectacular.views import (
    SpectacularJSONAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from tenant.models import Domain


def postprocess_schema_tenant_prefix(
    result: dict[str, Any], generator: Any, request: HttpRequest | None, public: bool
) -> dict[str, Any]:
    """Post-processing hook to inject tenant prefix into OpenAPI schema."""
    if public or not request:
        return result

    tenant = getattr(request, "tenant", None)
    if not tenant:
        return result

    tenant_schema = getattr(tenant, "schema_name", None)
    if not tenant_schema:
        return result

    subfolder_prefix = getattr(settings, "TENANT_SUBFOLDER_PREFIX", "r")

    try:
        domain = (
            Domain.objects.select_related("tenant")
            .filter(tenant__schema_name=tenant_schema)
            .first()
        )
        if not domain:
            return result

        tenant_name = (
            domain.domain.split(".")[0] if "." in domain.domain else domain.domain
        )
        tenant_prefix = f"/{subfolder_prefix}/{tenant_name}"

        base_url = request.build_absolute_uri("/").rstrip("/")
        server_url = f"{base_url}{tenant_prefix}"

        result["servers"] = [
            {
                "url": server_url,
                "description": f"Tenant: {tenant_name}",
            }
        ]
    except Exception:
        pass

    return result


class TenantAwareSpectacularMixin:
    """
    Injects the tenant prefix (/r/<tenant>) into:
      - OpenAPI Server URL
      - All schema paths
    """

    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> Any:
        response = super().get(request, *args, **kwargs)
        if hasattr(response, "data") and isinstance(response.data, dict):
            schema = response.data
            modified_schema = postprocess_schema_tenant_prefix(
                schema, None, request, False
            )
            response.data = modified_schema
        return response


class TenantAwareSpectacularJSONAPIView(
    TenantAwareSpectacularMixin, SpectacularJSONAPIView
):
    pass


class TenantAwareSpectacularSwaggerView(
    TenantAwareSpectacularMixin, SpectacularSwaggerView
):
    pass


class TenantAwareSpectacularRedocView(
    TenantAwareSpectacularMixin, SpectacularRedocView
):
    pass

