from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

from api_change.models import APISchemaSnapshot

logger = logging.getLogger(__name__)


class APIChangeDetector:
    """Detects changes in API schema by comparing current schema with previous snapshot."""

    @staticmethod
    def get_current_schema(request: Any | None = None) -> dict[str, Any]:
        """Generate current OpenAPI schema."""
        from drf_spectacular.generators import SchemaGenerator

        generator = SchemaGenerator()
        if request:
            if not hasattr(request, "user"):
                from django.contrib.auth.models import AnonymousUser

                request.user = AnonymousUser()
            schema = generator.get_schema(request=request, public=True)
        else:
            schema = generator.get_schema(public=True)
        return schema if isinstance(schema, dict) else {}

    @staticmethod
    def get_schema_hash(schema: dict[str, Any]) -> str:
        schema_str = json.dumps(schema, sort_keys=True)
        return hashlib.sha256(schema_str.encode()).hexdigest()

    @staticmethod
    def normalize_path(path: str) -> str:
        if path.startswith("/r/"):
            parts = path.split("/")
            if len(parts) >= 3:
                return "/" + "/".join(parts[3:])
        return path

    @staticmethod
    def extract_endpoints(schema: dict[str, Any]) -> dict[str, dict[str, Any]]:
        endpoints: dict[str, dict[str, Any]] = {}
        paths = schema.get("paths", {})

        for path, methods in paths.items():
            normalized_path = APIChangeDetector.normalize_path(path)
            endpoints[normalized_path] = {}
            for method, details in methods.items():
                if method.lower() in ["get", "post", "put", "patch", "delete"]:
                    endpoints[normalized_path][method.upper()] = {
                        "operationId": details.get("operationId"),
                        "summary": details.get("summary"),
                        "tags": details.get("tags", []),
                        "deprecated": details.get("deprecated", False),
                        "requestBody": details.get("requestBody"),
                        "responses": details.get("responses", {}),
                        "parameters": details.get("parameters", []),
                    }
        return endpoints

    @staticmethod
    def compare_schemas(
        old_schema: dict[str, Any], new_schema: dict[str, Any]
    ) -> dict[str, Any]:
        """Compare two schemas and detect changes."""
        old_endpoints = APIChangeDetector.extract_endpoints(old_schema)
        new_endpoints = APIChangeDetector.extract_endpoints(new_schema)

        changes: dict[str, Any] = {
            "new_endpoints": [],
            "removed_endpoints": [],
            "modified_endpoints": [],
            "deprecated_endpoints": [],
            "new_deprecations": [],
        }

        for path, methods in new_endpoints.items():
            if path not in old_endpoints:
                for method, details in methods.items():
                    changes["new_endpoints"].append(
                        {
                            "path": path,
                            "method": method,
                            "operationId": details.get("operationId"),
                            "summary": details.get("summary"),
                            "tags": details.get("tags", []),
                        }
                    )
            else:
                for method, details in methods.items():
                    old_method = old_endpoints[path].get(method)
                    if not old_method:
                        changes["new_endpoints"].append(
                            {
                                "path": path,
                                "method": method,
                                "operationId": details.get("operationId"),
                                "summary": details.get("summary"),
                                "tags": details.get("tags", []),
                            }
                        )
                    else:
                        modifications = APIChangeDetector._compare_endpoint(
                            old_method, details
                        )
                        if modifications:
                            changes["modified_endpoints"].append(
                                {
                                    "path": path,
                                    "method": method,
                                    "operationId": details.get("operationId"),
                                    "modifications": modifications,
                                }
                            )

                        if details.get("deprecated") and not old_method.get(
                            "deprecated"
                        ):
                            changes["new_deprecations"].append(
                                {
                                    "path": path,
                                    "method": method,
                                    "operationId": details.get("operationId"),
                                }
                            )

        for path, methods in old_endpoints.items():
            if path not in new_endpoints:
                for method in methods:
                    changes["removed_endpoints"].append(
                        {"path": path, "method": method}
                    )
            else:
                for method in methods:
                    if method not in new_endpoints[path]:
                        changes["removed_endpoints"].append(
                            {"path": path, "method": method}
                        )

        return changes

    @staticmethod
    def _compare_endpoint(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
        """Compare individual endpoint and return list of modifications."""
        modifications = []

        old_request = old.get("requestBody", {})
        new_request = new.get("requestBody", {})

        if json.dumps(old_request, sort_keys=True) != json.dumps(
            new_request, sort_keys=True
        ):
            modifications.append("request_body")

        old_responses = old.get("responses", {})
        new_responses = new.get("responses", {})

        if json.dumps(old_responses, sort_keys=True) != json.dumps(
            new_responses, sort_keys=True
        ):
            modifications.append("response_schema")

        old_params = old.get("parameters", [])
        new_params = new.get("parameters", [])

        if json.dumps(old_params, sort_keys=True) != json.dumps(
            new_params, sort_keys=True
        ):
            modifications.append("parameters")

        return modifications

    @staticmethod
    def detect_changes(request: Any | None = None) -> dict[str, Any]:
        current_schema = APIChangeDetector.get_current_schema(request)
        current_hash = APIChangeDetector.get_schema_hash(current_schema)

        import time

        from django.db import connection, transaction
        from django.db.utils import IntegrityError, OperationalError

        max_retries = 3
        retry_delay = 1

        for attempt in range(max_retries):
            try:
                with transaction.atomic():
                    snapshot_exists = APISchemaSnapshot.objects.filter(
                        schema_hash=current_hash
                    ).exists()

                    if snapshot_exists:
                        return {
                            "has_changes": False,
                            "message": "No changes detected (snapshot already exists)",
                            "changes": {},
                            "snapshot_exists": True,
                        }

                    latest_snapshot = APISchemaSnapshot.objects.first()

                    if not latest_snapshot:
                        APISchemaSnapshot.objects.create(
                            version="v1",
                            schema_hash=current_hash,
                            schema_data=current_schema,
                            detected_changes={},
                        )
                        return {
                            "has_changes": False,
                            "message": "Initial schema snapshot created",
                            "changes": {},
                        }

                    if latest_snapshot.schema_hash == current_hash:
                        return {
                            "has_changes": False,
                            "message": "No changes detected",
                            "changes": {},
                        }

                    changes = APIChangeDetector.compare_schemas(
                        latest_snapshot.schema_data, current_schema
                    )

                    try:
                        APISchemaSnapshot.objects.create(
                            version="v1",
                            schema_hash=current_hash,
                            schema_data=current_schema,
                            detected_changes=changes,
                        )
                    except IntegrityError:
                        return {
                            "has_changes": False,
                            "message": "Snapshot already exists (race condition avoided)",
                            "changes": changes,
                            "snapshot_exists": True,
                        }

                return {
                    "has_changes": True,
                    "message": "API changes detected and saved",
                    "changes": changes,
                }

            except OperationalError as e:
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Database connection error (attempt {attempt + 1}/{max_retries}): {str(e)}"
                    )
                    logger.info(f"Retrying in {retry_delay} second(s)...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    connection.close()
                    continue
                else:
                    return {
                        "has_changes": False,
                        "message": f"Database connection error after {max_retries} attempts: {str(e)}. Please ensure database is accessible.",
                        "changes": {},
                        "error": True,
                    }
            except IntegrityError:
                raise
            except Exception:
                connection.close()
                raise

        return {
            "has_changes": False,
            "message": "Failed to detect changes after all retries",
            "changes": {},
            "error": True,
        }

