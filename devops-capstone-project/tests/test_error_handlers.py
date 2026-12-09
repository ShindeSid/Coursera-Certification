"""
Test cases for the JSON error handlers
"""
import unittest
from werkzeug.exceptions import BadRequest, UnsupportedMediaType
from service import app
from service.common import error_handlers, status
from service.models import DataValidationError


class TestErrorHandlers(unittest.TestCase):
    """Every error must come back as JSON, never as an HTML page"""

    def setUp(self):
        """Runs before each test"""
        self.client = app.test_client()
        self.client.environ_base["HTTP_X_FORWARDED_PROTO"] = "https"

    def _check(self, resp, code, error):
        """Common assertions for a JSON error response"""
        self.assertEqual(resp.status_code, code)
        self.assertEqual(resp.mimetype, "application/json")
        data = resp.get_json()
        self.assertEqual(data["status"], code)
        self.assertEqual(data["error"], error)
        self.assertIn("message", data)

    def test_bad_request(self):
        """It should return 400 as JSON"""
        with app.test_request_context():
            resp, code = error_handlers.bad_request(BadRequest("bad data"))
        self.assertEqual(code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(resp.get_json()["error"], "Bad Request")

    def test_data_validation_error(self):
        """It should map a DataValidationError to 400"""
        with app.test_request_context():
            resp, code = error_handlers.request_validation_error(DataValidationError("missing name"))
        self.assertEqual(code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("missing name", resp.get_json()["message"])

    def test_not_found(self):
        """It should return 404 as JSON for an unknown URL"""
        self._check(self.client.get("/no-such-url"), status.HTTP_404_NOT_FOUND, "Not Found")

    def test_method_not_allowed(self):
        """It should return 405 as JSON for a wrong method"""
        self._check(self.client.post("/health"), status.HTTP_405_METHOD_NOT_ALLOWED, "Method not Allowed")

    def test_unsupported_media_type(self):
        """It should return 415 as JSON"""
        with app.test_request_context():
            resp, code = error_handlers.unsupported_media_type(UnsupportedMediaType("wrong type"))
        self.assertEqual(code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
        self.assertEqual(resp.get_json()["error"], "Unsupported media type")

    def test_internal_server_error(self):
        """It should return 500 as JSON"""
        with app.test_request_context():
            resp, code = error_handlers.internal_server_error(Exception("boom"))
        self.assertEqual(code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(resp.get_json()["error"], "Internal Server Error")
