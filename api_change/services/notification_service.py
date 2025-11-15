from __future__ import annotations

import time
from typing import Any

import requests
from django.conf import settings
from django.utils import timezone

from api_change.models import APIChangeNotification, APISchemaSnapshot


class APINotificationService:
    """Service for sending API change notifications via Telegram."""

    @staticmethod
    def format_changes_message(changes: dict[str, Any]) -> str:
        """Format changes into a readable Telegram message."""
        lines = ["🚀 *API Changes Detected*\n"]

        if changes.get("new_endpoints"):
            lines.append(f"✨ *New Endpoints ({len(changes['new_endpoints'])}):*")
            for endpoint in changes["new_endpoints"][:10]:
                method = endpoint.get("method", "")
                path = endpoint.get("path", "")
                summary = endpoint.get("summary", "")
                lines.append(f"  • `{method}` `{path}`")
                if summary:
                    lines.append(f"    _{summary}_")
            if len(changes["new_endpoints"]) > 10:
                lines.append(f"  ... and {len(changes['new_endpoints']) - 10} more")
            lines.append("")

        if changes.get("modified_endpoints"):
            lines.append(
                f"🔧 *Modified Endpoints ({len(changes['modified_endpoints'])}):*"
            )
            for endpoint in changes["modified_endpoints"][:10]:
                method = endpoint.get("method", "")
                path = endpoint.get("path", "")
                mods = ", ".join(endpoint.get("modifications", []))
                lines.append(f"  • `{method}` `{path}`")
                if mods:
                    lines.append(f"    _Changes: {mods}_")
            if len(changes["modified_endpoints"]) > 10:
                lines.append(
                    f"  ... and {len(changes['modified_endpoints']) - 10} more"
                )
            lines.append("")

        if changes.get("removed_endpoints"):
            lines.append(
                f"🗑️ *Removed Endpoints ({len(changes['removed_endpoints'])}):*"
            )
            for endpoint in changes["removed_endpoints"][:10]:
                method = endpoint.get("method", "")
                path = endpoint.get("path", "")
                lines.append(f"  • `{method}` `{path}`")
            if len(changes["removed_endpoints"]) > 10:
                lines.append(f"  ... and {len(changes['removed_endpoints']) - 10} more")
            lines.append("")

        if changes.get("new_deprecations"):
            lines.append(f"⚠️ *Newly Deprecated ({len(changes['new_deprecations'])}):*")
            for endpoint in changes["new_deprecations"][:10]:
                method = endpoint.get("method", "")
                path = endpoint.get("path", "")
                lines.append(f"  • `{method}` `{path}`")
            if len(changes["new_deprecations"]) > 10:
                lines.append(f"  ... and {len(changes['new_deprecations']) - 10} more")
            lines.append("")

        lines.append(
            f"📅 _Detected at: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}_"
        )

        return "\n".join(lines)

    @staticmethod
    def send_telegram_notification(
        snapshot: APISchemaSnapshot, chat_id: str | None = None
    ) -> tuple[bool, str]:
        """Send notification via Telegram."""
        telegram_bot_token = getattr(settings, "TELEGRAM_BOT_TOKEN", None)
        telegram_chat_id = getattr(settings, "TELEGRAM_CHAT_ID", None)

        if not telegram_bot_token:
            return False, "Telegram bot token not configured"

        chat_id = chat_id or telegram_chat_id
        if not chat_id:
            return False, "Telegram chat ID not configured"

        message = APINotificationService.format_changes_message(snapshot.detected_changes)

        url = f"https://api.telegram.org/bot{telegram_bot_token}/sendMessage"

        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "Markdown",
        }

        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            try:
                response = requests.post(url, json=payload, timeout=(10, 30))
                response.raise_for_status()

                result = response.json()
                if not result.get("ok"):
                    error_msg = result.get("description", "Unknown error")
                    if attempt == max_retries - 1:
                        APIChangeNotification.objects.create(
                            snapshot=snapshot,
                            notification_type="telegram",
                            recipient=chat_id,
                            status="failed",
                            error_message=error_msg,
                        )
                        return False, f"Telegram API error: {error_msg}"
                    time.sleep(retry_delay * (attempt + 1))
                    continue

                APIChangeNotification.objects.create(
                    snapshot=snapshot,
                    notification_type="telegram",
                    recipient=chat_id,
                    status="sent",
                )

                return True, "Telegram notification sent successfully"
            except requests.exceptions.Timeout as e:
                if attempt == max_retries - 1:
                    APIChangeNotification.objects.create(
                        snapshot=snapshot,
                        notification_type="telegram",
                        recipient=chat_id or "unknown",
                        status="failed",
                        error_message=str(e),
                    )
                    return False, f"Telegram notification failed: {str(e)}"
                time.sleep(retry_delay * (attempt + 1))
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    APIChangeNotification.objects.create(
                        snapshot=snapshot,
                        notification_type="telegram",
                        recipient=chat_id or "unknown",
                        status="failed",
                        error_message=str(e),
                    )
                    return False, f"Telegram notification failed: {str(e)}"
                time.sleep(retry_delay * (attempt + 1))
            except Exception as e:
                APIChangeNotification.objects.create(
                    snapshot=snapshot,
                    notification_type="telegram",
                    recipient=chat_id or "unknown",
                    status="failed",
                    error_message=str(e),
                )
                return False, f"Telegram notification failed: {str(e)}"

        return False, "Telegram notification failed after retries"

    @staticmethod
    def send_notification(
        snapshot: APISchemaSnapshot, chat_id: str | None = None
    ) -> dict[str, Any]:
        """Send Telegram notification."""
        success, message = APINotificationService.send_telegram_notification(
            snapshot, chat_id
        )
        return {"success": success, "message": message}

