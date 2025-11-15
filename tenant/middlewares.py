from django.core.cache import cache
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.http import Http404
from django.urls import clear_url_caches, set_urlconf
from django.utils import timezone
from django_tenants.middleware import TenantMainMiddleware
from django_tenants.utils import (
    get_public_schema_name,
    get_subfolder_prefix,
    get_tenant,
    get_tenant_domain_model,
    get_tenant_model,
)

from tenant.models import Client
from tenant.url_resolvers import get_subfolder_urlconf


class TenantTimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant = get_tenant(request)
        cache_key = f"timezone:{tenant.schema_name}"

        tz = cache.get(cache_key)
        if not tz:
            tz = tenant.timezone
            cache.set(cache_key, tz, timeout=60 * 60)

        try:
            timezone.activate(tz)
        except Exception:
            timezone.deactivate()

        response = self.get_response(request)
        timezone.deactivate()
        return response


class TenantSubfolderMiddleware(TenantMainMiddleware):
    """
    Selects the proper tenant using the path subfolder prefix.
    """

    TENANT_NOT_FOUND_EXCEPTION = Http404

    def __init__(self, get_response):
        super().__init__(get_response)
        self.get_response = get_response
        if not get_subfolder_prefix():
            raise ImproperlyConfigured(
                '"TenantSubfolderMiddleware" requires "TENANT_SUBFOLDER_PREFIX" '
                "present and non-empty in settings"
            )

    def process_request(self, request):
        if hasattr(request, "tenant"):
            return

        connection.set_schema_to_public()

        urlconf = None

        tenant_model = get_tenant_model()
        domain_model = get_tenant_domain_model()
        hostname = self.hostname_from_request(request)
        subfolder_prefix_path = f"/{get_subfolder_prefix()}/"

        if not request.path.startswith(subfolder_prefix_path):
            try:
                tenant = tenant_model.objects.get(
                    schema_name=get_public_schema_name()
                )
            except tenant_model.DoesNotExist as e:
                raise self.TENANT_NOT_FOUND_EXCEPTION(
                    "Unable to find public tenant"
                ) from e

            self.setup_url_routing(request, force_public=True)

        else:
            path_chunks = request.path[len(subfolder_prefix_path) :].split("/")
            tenant_subfolder = path_chunks[0]

            try:
                tenant = Client.objects.get(schema_name=tenant_subfolder)

            except Client.DoesNotExist:
                return self.no_tenant_found(request, tenant_subfolder)

            tenant.domain_subfolder = tenant_subfolder
            urlconf = get_subfolder_urlconf(tenant)

        tenant.domain_url = hostname
        request.tenant = tenant

        connection.set_tenant(request.tenant)
        clear_url_caches()

        if urlconf:
            request.urlconf = urlconf
            set_urlconf(urlconf)

    def no_tenant_found(self, request, hostname):
        """What should happen if no tenant is found."""
        raise self.TENANT_NOT_FOUND_EXCEPTION(f'No tenant for subfolder "{hostname}"')

