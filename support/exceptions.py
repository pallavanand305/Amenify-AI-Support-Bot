"""Custom DRF exception handler — returns consistent JSON error shapes."""

from __future__ import annotations

import structlog
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = structlog.get_logger(__name__)


def custom_exception_handler(exc, context) -> Response | None:
    response = exception_handler(exc, context)

    if response is not None:
        logger.warning(
            "api_error",
            status_code=response.status_code,
            detail=str(exc),
        )
        # Normalise all error responses to {"errors": ...}
        if "detail" in response.data:
            response.data = {"errors": {"detail": [str(response.data["detail"])]}}

    return response
