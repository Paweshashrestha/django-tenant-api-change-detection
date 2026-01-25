from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django_tenants.utils import get_public_schema_name

from tenant.models import Client, Domain


class Command(BaseCommand):
    help = "Create a new tenant with schema and domain"

    def add_arguments(self, parser):
        parser.add_argument(
            "--schema",
            type=str,
            required=True,
            help="Schema name for the tenant (required)",
        )
        parser.add_argument(
            "--domain",
            type=str,
            required=True,
            help="Subdomain for the tenant (e.g., acme.localhost) (required)",
        )
        parser.add_argument(
            "--name",
            type=str,
            help="Display name for the tenant (defaults to schema name)",
        )
        parser.add_argument(
            "--timezone",
            type=str,
            default="UTC",
            help="Timezone for the tenant (default: UTC)",
        )
        parser.add_argument(
            "--primary",
            action="store_true",
            default=True,
            help="Mark domain as primary (default: True)",
        )
        parser.add_argument(
            "--no-migrate",
            action="store_true",
            help="Skip running migrations for the new tenant schema",
        )

    def handle(self, *args, **options):
        schema_name = options["schema"]
        domain = options["domain"]
        name = options["name"] or schema_name
        timezone = options["timezone"]
        is_primary = options["primary"]
        no_migrate = options["no_migrate"]

        public_schema_name = get_public_schema_name()

        if schema_name == public_schema_name:
            raise CommandError(
                f"Schema name '{schema_name}' is reserved for the public tenant. "
                f"Use 'create_public_tenant' command instead."
            )

        if Client.objects.filter(schema_name=schema_name).exists():
            raise CommandError(f"Tenant with schema '{schema_name}' already exists")

        if Domain.objects.filter(domain=domain).exists():
            raise CommandError(f"Domain '{domain}' is already in use")

        self.stdout.write(f"Creating tenant '{name}' with schema: {schema_name}")

        try:
            client = Client.objects.create(
                schema_name=schema_name,
                name=name,
                timezone=timezone,
            )
            self.stdout.write(
                self.style.SUCCESS(f"✓ Tenant '{name}' created successfully")
            )
        except Exception as e:
            raise CommandError(f"Failed to create tenant: {e}") from e

        try:
            Domain.objects.create(
                domain=domain,
                tenant=client,
                is_primary=is_primary,
            )
            self.stdout.write(
                self.style.SUCCESS(f"✓ Domain '{domain}' created for tenant")
            )
        except Exception as e:
            client.delete()
            raise CommandError(f"Failed to create domain: {e}") from e

        if not no_migrate:
            self.stdout.write(f"Running migrations for tenant schema '{schema_name}'...")
            try:
                call_command("migrate_schemas", "--tenant", tenant=[schema_name])
                self.stdout.write(
                    self.style.SUCCESS("✓ Migrations completed successfully")
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f"⚠ Migration failed: {e}. You can run migrations manually later."
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nTenant setup complete!\n"
                f"  Schema: {schema_name}\n"
                f"  Name: {name}\n"
                f"  Domain: {domain}\n"
                f"  Timezone: {timezone}\n"
                f"  API URL: http://{domain}/api/v1/\n"
            )
        )

