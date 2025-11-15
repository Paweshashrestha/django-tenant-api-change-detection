from django.db import models

from core.models import BaseModel


class APISchemaSnapshot(BaseModel):
    """Stores OpenAPI schema snapshots for change detection."""

    version = models.CharField(max_length=50, db_index=True)
    schema_hash = models.CharField(max_length=64, db_index=True, unique=True)
    schema_data = models.JSONField()
    detected_changes = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "api_schema_snapshots"
        ordering = ["-created_at"]
        get_latest_by = "created_at"

    def __str__(self) -> str:
        return f"Schema v{self.version}({self.created_at.date()})"


class APIChangeNotification(BaseModel):
    """Tracks API change notifications sent to frontend."""

    snapshot = models.ForeignKey(
        APISchemaSnapshot,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    notification_type = models.CharField(
        max_length=20, choices=[("telegram", "Telegram")], default="telegram"
    )
    recipient = models.CharField(max_length=255)
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("sent", "Sent"),
            ("failed", "Failed"),
        ],
        default="pending",
    )
    error_message = models.TextField(blank=True)

    class Meta:
        db_table = "api_change_notifications"
        ordering = ["-sent_at"]

