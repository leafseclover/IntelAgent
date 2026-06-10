"""Custom exception handler for consistent API error responses."""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        response.data = {
            "success": False,
            "data": None,
            "message": _extract_error_message(detail),
        }
        response.data["meta"] = None
    return response


def _extract_error_message(detail):
    """Extract a readable error string from DRF's nested error dict."""
    if isinstance(detail, dict):
        first_key = next(iter(detail))
        return _extract_error_message(detail[first_key])
    if isinstance(detail, list):
        return _extract_error_message(detail[0]) if detail else "Unknown error"
    return str(detail)
