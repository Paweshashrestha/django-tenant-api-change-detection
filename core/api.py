from django.urls import path

from api_change.views.changelog_views import APIChangelogView
from api_change.views.spectacular_views import (
    TenantAwareSpectacularJSONAPIView,
    TenantAwareSpectacularRedocView,
    TenantAwareSpectacularSwaggerView,
)

docs = [
    path("api/v1/schema/", TenantAwareSpectacularJSONAPIView.as_view(), name="schema"),
    path(
        "api/v1/docs/", TenantAwareSpectacularSwaggerView.as_view(), name="swagger-ui"
    ),
    path("api/v1/redoc/", TenantAwareSpectacularRedocView.as_view(), name="redoc"),
    path("api/v1/changelogs/", APIChangelogView.as_view(), name="api-changelog"),
]

api_v1 = docs

