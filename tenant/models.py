from django.db import models
from django_tenants.models import DomainMixin, TenantMixin
from timezone_field import TimeZoneField

from core.models import BaseModel


class Client(TenantMixin):
    name = models.CharField(max_length=100)
    paid_until = models.DateField()
    on_trial = models.BooleanField()
    created_on = models.DateField(auto_now_add=True)
    timezone = TimeZoneField(default="UTC")

    auto_create_schema = True

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"


class Domain(DomainMixin):
    pass

