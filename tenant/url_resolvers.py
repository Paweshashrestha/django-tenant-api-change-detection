import re
import sys
from importlib import import_module

from django.conf import settings
from django.db import connection
from django.urls import URLResolver
from django.urls import reverse as reverse_default
from django.utils.functional import lazy
from django_tenants.utils import (
    clean_tenant_url,
    get_subfolder_prefix,
    get_tenant_domain_model,
    get_tenant_types,
    has_multi_type_tenants,
)


def reverse(viewname, urlconf=None, args=None, kwargs=None, current_app=None):
    url = reverse_default(viewname, urlconf, args, kwargs, current_app=current_app)
    return clean_tenant_url(url)


reverse_lazy = lazy(reverse, str)


class TenantPrefixPattern:
    converters = {}

    @property
    def tenant_prefix(self):
        _DomainModel = get_tenant_domain_model()
        subfolder_prefix = get_subfolder_prefix()

        try:
            domain = _DomainModel.objects.get(
                tenant__schema_name=connection.schema_name
            )
            return (
                f"{subfolder_prefix}/{(domain.domain).split('.')[0]}/"
                if subfolder_prefix
                else f"{domain.domain}/"
            )
        except _DomainModel.DoesNotExist:
            return "/"

    @property
    def regex(self):
        return re.compile(self.tenant_prefix)

    def match(self, path):
        tenant_prefix = self.tenant_prefix
        if path.startswith(tenant_prefix):
            return path[len(tenant_prefix) :], (), {}
        return None

    def check(self):
        return []

    def describe(self):
        return f"'{self}'"

    def __str__(self):
        return self.tenant_prefix


def tenant_patterns(*urls):
    return [URLResolver(TenantPrefixPattern(), list(urls))]


def get_dynamic_tenant_prefixed_urlconf(urlconf, dynamic_path):
    from types import ModuleType

    class LazyURLConfModule(ModuleType):
        def __getattr__(self, attr):
            mod = import_module(urlconf)
            if attr == "urlpatterns":
                original = mod.urlpatterns
                wrapped = tenant_patterns(*original)
                return wrapped
            return getattr(mod, attr)

    return LazyURLConfModule(dynamic_path)


def get_subfolder_urlconf(tenant):
    if has_multi_type_tenants():
        urlconf = get_tenant_types()[tenant.get_tenant_type()]["URLCONF"]
    else:
        urlconf = settings.ROOT_URLCONF
    dynamic_path = urlconf + "_dynamically_tenant_prefixed"
    if not sys.modules.get(dynamic_path):
        sys.modules[dynamic_path] = get_dynamic_tenant_prefixed_urlconf(
            urlconf, dynamic_path
        )

    return dynamic_path

