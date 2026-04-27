"""
Support chat view.

POST /support/chat
------------------
Accepts a JSON body with a `message` field, runs it through the AI client,
and returns a structured JSON response.
"""

from __future__ import annotations

import structlog
from django.views.generic import TemplateView
from rest_framework import status
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .ai_client import FALLBACK_RESPONSE, get_support_response
from .serializers import ChatRequestSerializer

logger = structlog.get_logger(__name__)


class SupportChatView(APIView):
    """
    AI-powered customer support chat endpoint.

    Request
    -------
    POST /support/chat
    Content-Type: application/json

    {
        "message": "How do I cancel a booking?"
    }

    Response 200
    ------------
    {
        "reply": "Go to 'My Bookings' in the app ...",
        "source": "faq_ai"
    }

    Response 400
    ------------
    {
        "errors": { "message": ["Message cannot be blank."] }
    }
    """

    def post(self, request: Request) -> Response:
        serializer = ChatRequestSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {"errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user_message: str = serializer.validated_data["message"]

        logger.info("chat_request_received", message_length=len(user_message))

        reply = get_support_response(user_message)

        source = "fallback" if reply == FALLBACK_RESPONSE else "faq_ai"

        logger.info("chat_response_sent", source=source)

        return Response(
            {"reply": reply, "source": source},
            status=status.HTTP_200_OK,
        )


class UIView(TemplateView):
    """Serves the minimal chat UI at GET /."""

    template_name = "index.html"


@api_view(["GET"])
@throttle_classes([])  # health check must never be throttled
def health_check(request: Request) -> Response:
    """
    GET /health

    Used by load balancers and container orchestrators to verify the
    process is alive and ready to serve traffic.
    Returns 200 as long as the Django application is running.
    """
    return Response({"status": "ok"}, status=status.HTTP_200_OK)
