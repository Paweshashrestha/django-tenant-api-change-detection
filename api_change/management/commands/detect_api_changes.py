from django.core.management.base import BaseCommand

from api_change.models import APISchemaSnapshot
from api_change.services.api_change_detector_service import APIChangeDetector
from api_change.services.notification_service import APINotificationService


class Command(BaseCommand):
    help = "Detect API changes and send Telegram notifications"

    def add_arguments(self, parser):
        parser.add_argument(
            "--notify",
            action="store_true",
            help="Send Telegram notifications if changes are detected",
        )
        parser.add_argument(
            "--chat-id",
            type=str,
            help="Telegram chat ID (overrides TELEGRAM_CHAT_ID setting)",
        )

    def handle(self, *args, **options):
        result = APIChangeDetector.detect_changes()

        if result.get("error"):
            self.stdout.write(self.style.ERROR(f"✗ {result['message']}"))
            return

        if result["has_changes"]:
            self.stdout.write(
                self.style.SUCCESS(f"✓ Changes detected: {result['message']}")
            )

            changes = result["changes"]
            self.stdout.write(f"  • New endpoints: {len(changes.get('new_endpoints', []))}")
            self.stdout.write(
                f"  • Modified endpoints: {len(changes.get('modified_endpoints', []))}"
            )
            self.stdout.write(
                f"  • Removed endpoints: {len(changes.get('removed_endpoints', []))}"
            )
            self.stdout.write(
                f"  • New deprecations: {len(changes.get('new_deprecations', []))}"
            )

            if options["notify"]:
                from django.db.utils import OperationalError

                try:
                    latest_snapshot = APISchemaSnapshot.objects.first()
                    if latest_snapshot:
                        chat_id = options.get("chat_id")

                        result_dict = APINotificationService.send_notification(
                            latest_snapshot, chat_id=chat_id
                        )

                        if result_dict["success"]:
                            self.stdout.write(
                                self.style.SUCCESS(f"✓ {result_dict['message']}")
                            )
                        else:
                            self.stdout.write(
                                self.style.ERROR(f"✗ {result_dict['message']}")
                            )
                except (OperationalError, Exception) as e:
                    self.stdout.write(
                        self.style.ERROR(f"✗ Failed to send notification: {str(e)}")
                    )
        else:
            self.stdout.write(self.style.SUCCESS(f"✓ {result['message']}"))

