"""Consistent JSON error responses for the whole API."""
import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        # Unhandled exception: log it and return a generic 500 instead of an HTML page.
        logger.exception("Unhandled API error", exc_info=exc)
        return Response(
            {"success": False, "error": "Internal server error."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    response.data = {"success": False, "error": response.data}
    return response
