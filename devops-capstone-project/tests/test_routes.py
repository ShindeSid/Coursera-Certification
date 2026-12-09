"""
Test cases for the Accounts service routes
"""
import unittest
from service import app
from service.common import status


class TestAccountService(unittest.TestCase):
    """Accounts service tests"""

    def setUp(self):
        """Runs before each test"""
        self.client = app.test_client()

    def test_index(self):
        """It should return the service name and version"""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(data["name"], "Accounts REST API Service")

    def test_health(self):
        """It should be healthy"""
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(data["status"], "OK")
