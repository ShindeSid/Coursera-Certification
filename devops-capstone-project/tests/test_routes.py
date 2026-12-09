"""
Test cases for the Accounts service routes
"""
import unittest
from service import app
from service.common import status
from service.models import Account, db
from tests.factories import AccountFactory

BASE_URL = "/accounts"


class TestAccountService(unittest.TestCase):
    """Accounts service tests"""

    @classmethod
    def setUpClass(cls):
        """Runs once before the test suite"""
        app.config["TESTING"] = True
        app.logger.setLevel("CRITICAL")

    def setUp(self):
        """Runs before each test: empty table and a fresh client"""
        db.session.query(Account).delete()
        db.session.commit()
        self.client = app.test_client()

    def tearDown(self):
        """Release the session after each test"""
        db.session.remove()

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

    def test_create_account(self):
        """It should create a new Account"""
        account = AccountFactory()
        resp = self.client.post(BASE_URL, json=account.serialize(), content_type="application/json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        location = resp.headers.get("Location")
        self.assertIsNotNone(location)
        new_account = resp.get_json()
        self.assertEqual(location, f"{BASE_URL}/{new_account['id']}")
        self.assertEqual(new_account["name"], account.name)
        self.assertEqual(new_account["email"], account.email)
        self.assertEqual(new_account["address"], account.address)
        self.assertEqual(new_account["phone_number"], account.phone_number)
        self.assertEqual(new_account["date_joined"], str(account.date_joined))

    def test_create_account_bad_data(self):
        """It should return 400 when required data is missing"""
        resp = self.client.post(BASE_URL, json={"name": "No Email"}, content_type="application/json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_account_no_content_type(self):
        """It should return 415 when there is no Content-Type"""
        resp = self.client.post(BASE_URL)
        self.assertEqual(resp.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    def test_create_account_wrong_content_type(self):
        """It should return 415 for a Content-Type other than JSON"""
        resp = self.client.post(BASE_URL, data="hello", content_type="text/plain")
        self.assertEqual(resp.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
