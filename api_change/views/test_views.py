from __future__ import annotations

from typing import Any

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


@extend_schema(
    tags=["test"],
    summary="Test API Endpoint",
    description="A simple test endpoint to verify API change detection is working.",
    responses={
        200: OpenApiResponse(
            description="Test response with sample data",
        )
    },
)
class TestAPIView(APIView):
    """
    Test API endpoint for verifying API change detection.
    """

    permission_classes = []

    def get(self, request: Any) -> Response:
        """
        Get test data.
        """
        return Response(
            {
                "message": "Test API endpoint is working!",
                "status": "success",
                "data": {
                    "endpoint": "/api/v1/test/",
                    "method": "GET",
                    "description": "This is a test endpoint to verify API change detection",
                },
            },
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["test"],
        summary="Test POST Endpoint",
        description="A test POST endpoint to verify API change detection.",
        responses={
            201: OpenApiResponse(
                description="Test POST response",
            )
        },
    )
    def post(self, request: Any) -> Response:
        """
        Post test data.
        """
        return Response(
            {
                "message": "Test POST endpoint is working!",
                "status": "success",
                "received_data": request.data,
            },
            status=status.HTTP_201_CREATED,
        )

