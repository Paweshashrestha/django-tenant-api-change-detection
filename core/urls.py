from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

from core.api import api_v1


def health(request):
    return JsonResponse({"health": "ok"})


urlpatterns = [
    path("health/", health, name="health"),
    path("admin/", admin.site.urls),
]

urlpatterns += api_v1

