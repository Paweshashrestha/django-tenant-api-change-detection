from __future__ import annotations

from typing import Any

from django.utils import timezone
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from api_change.models import APISchemaSnapshot


@extend_schema(
    tags=["api"],
    summary="API Changelog",
    description="""
    Returns the API changelog and version history. This endpoint provides information about:
    - Current API version
    - Recent changes and updates
    - Deprecated endpoints
    - Breaking changes
    - New features and improvements
    """,
    responses={
        200: OpenApiResponse(
            description="API changelog and version information",
        )
    },
)
class APIChangelogView(APIView):
    """
    API Changelog endpoint providing version history and changes.
    """

    permission_classes = []

    def get(self, request: Any) -> Response:
        """
        Get API changelog and version information from detected changes.
        """
        snapshots = APISchemaSnapshot.objects.all()[:20]

        changelog_entries = []
        for snapshot in snapshots:
            changes = snapshot.detected_changes or {}
            entry_changes = []

            if changes.get("new_endpoints"):
                for endpoint in changes["new_endpoints"]:
                    entry_changes.append(
                        {
                            "type": "feature",
                            "category": endpoint.get("tags", ["api"])[0]
                            if endpoint.get("tags")
                            else "api",
                            "description": endpoint.get("summary")
                            or f"New {endpoint.get('method')} endpoint",
                            "endpoints": [
                                f"{endpoint.get('method')} {endpoint.get('path')}"
                            ],
                        }
                    )

            if changes.get("modified_endpoints"):
                for endpoint in changes["modified_endpoints"]:
                    mods = ", ".join(endpoint.get("modifications", []))
                    entry_changes.append(
                        {
                            "type": "change",
                            "category": "api",
                            "description": f"Modified endpoint: {mods}",
                            "endpoints": [
                                f"{endpoint.get('method')} {endpoint.get('path')}"
                            ],
                        }
                    )

            if changes.get("removed_endpoints"):
                for endpoint in changes["removed_endpoints"]:
                    entry_changes.append(
                        {
                            "type": "breaking",
                            "category": "api",
                            "description": "Endpoint removed",
                            "endpoints": [
                                f"{endpoint.get('method')} {endpoint.get('path')}"
                            ],
                        }
                    )

            if changes.get("new_deprecations"):
                deprecations = []
                for endpoint in changes["new_deprecations"]:
                    deprecations.append(
                        f"{endpoint.get('method')} {endpoint.get('path')}"
                    )

                entry_changes.append(
                    {
                        "type": "deprecation",
                        "category": "api",
                        "description": "Newly deprecated endpoints",
                        "endpoints": deprecations,
                    }
                )

            changelog_entries.append(
                {
                    "version": snapshot.version,
                    "release_date": snapshot.created_at.date().isoformat(),
                    "status": "current" if snapshot == snapshots[0] else "past",
                    "changes": entry_changes,
                    "deprecations": [
                        {
                            "endpoint": f"{e.get('method')} {e.get('path')}",
                            "operationId": e.get("operationId"),
                        }
                        for e in changes.get("new_deprecations", [])
                    ],
                    "breaking_changes": [
                        {
                            "endpoint": f"{e.get('method')} {e.get('path')}",
                            "description": "Endpoint removed",
                        }
                        for e in changes.get("removed_endpoints", [])
                    ],
                }
            )

        if not changelog_entries:
            changelog_entries.append(
                {
                    "version": "v1",
                    "release_date": timezone.now().date().isoformat(),
                    "status": "current",
                    "changes": [
                        {
                            "type": "feature",
                            "category": "api",
                            "description": "Initial API release",
                            "endpoints": ["All endpoints"],
                        }
                    ],
                    "deprecations": [],
                    "breaking_changes": [],
                }
            )

        changelog = {
            "changelog": changelog_entries,
            "deprecation_policy": {
                "notice_period_days": 90,
                "sunset_header": "Sunset",
                "replacement_header": "Link",
            },
        }

        return Response(changelog, status=status.HTTP_200_OK)

