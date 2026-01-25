from django.core.management.base import BaseCommand
from django_tenants.utils import get_public_schema_name

from tenant.models import Client, Domain


class Command(BaseCommand):
    help = "Create or verify the public tenant required for django-tenants"

    def add_arguments(self, parser):
        parser.add_argument(
            "--domain",
            type=str,
            default="localhost",
            help="Domain name for the public tenant (default: localhost)",
        )
        parser.add_argument(
            "--name",
            type=str,
            default="Public Tenant",
            help="Name for the public tenant (default: Public Tenant)",
        )

    def handle(self, *args, **options):
        domain = options["domain"]
        name = options["name"]
        public_schema_name = get_public_schema_name()

        self.stdout.write(f"Creating public tenant with schema: {public_schema_name}")

        public_client, created = Client.objects.get_or_create(
            schema_name=public_schema_name,
            defaults={"name": name},
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f"✓ Public tenant '{name}' created successfully")
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"⚠ Public tenant '{public_client.name}' already exists"
                )
            )

        domain_obj, domain_created = Domain.objects.get_or_create(
            domain=domain,
            tenant=public_client,
            defaults={"is_primary": True},
        )

        if domain_created:
            self.stdout.write(
                self.style.SUCCESS(f"✓ Domain '{domain}' created for public tenant")
            )
        else:
            self.stdout.write(
                self.style.WARNING(f"⚠ Domain '{domain}' already exists")
            )

        self.stdout.write(self.style.SUCCESS("Public tenant setup complete!"))

