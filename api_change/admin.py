from django.contrib import admin

from api_change.models import APIChangeNotification, APISchemaSnapshot


@admin.register(APISchemaSnapshot)
class APISchemaSnapshotAdmin(admin.ModelAdmin):
    list_display = ("version", "schema_hash", "created_at")
    readonly_fields = ("schema_hash", "schema_data", "detected_changes", "created_at", "updated_at")
    list_filter = ("version", "created_at")


@admin.register(APIChangeNotification)
class APIChangeNotificationAdmin(admin.ModelAdmin):
    list_display = ("snapshot", "notification_type", "recipient", "status", "sent_at")
    list_filter = ("status", "notification_type", "sent_at")
    readonly_fields = ("sent_at", "created_at", "updated_at")

