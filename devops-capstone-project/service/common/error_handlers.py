"""
JSON error handlers: every error response is JSON, never an HTML page
"""
from flask import jsonify
from service import app
from service.models import DataValidationError
from . import status


def _error(code, error, message):
    """Build the JSON error response and log it"""
    app.logger.warning(message)
    return jsonify(status=code, error=error, message=str(message)), code


@app.errorhandler(DataValidationError)
def request_validation_error(error):
    """Handles data validation errors as 400 Bad Request"""
    return bad_request(error)


@app.errorhandler(status.HTTP_400_BAD_REQUEST)
def bad_request(error):
    """Handles bad requests with 400_BAD_REQUEST"""
    return _error(status.HTTP_400_BAD_REQUEST, "Bad Request", error)


@app.errorhandler(status.HTTP_404_NOT_FOUND)
def not_found(error):
    """Handles resources not found with 404_NOT_FOUND"""
    return _error(status.HTTP_404_NOT_FOUND, "Not Found", error)


@app.errorhandler(status.HTTP_405_METHOD_NOT_ALLOWED)
def method_not_supported(error):
    """Handles unsupported HTTP methods with 405_METHOD_NOT_ALLOWED"""
    return _error(status.HTTP_405_METHOD_NOT_ALLOWED, "Method not Allowed", error)


@app.errorhandler(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
def unsupported_media_type(error):
    """Handles unsupported media requests with 415_UNSUPPORTED_MEDIA_TYPE"""
    return _error(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Unsupported media type", error)


@app.errorhandler(status.HTTP_500_INTERNAL_SERVER_ERROR)
def internal_server_error(error):
    """Handles unexpected server errors with 500_INTERNAL_SERVER_ERROR"""
    return _error(status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal Server Error", error)
