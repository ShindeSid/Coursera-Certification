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
        self.client.environ_base["HTTP_X_FORWARDED_PROTO"] = "https"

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

    def _create_accounts(self, count):
        """Create accounts through the API and return them"""
        accounts = []
        for _ in range(count):
            account = AccountFactory()
            resp = self.client.post(BASE_URL, json=account.serialize(), content_type="application/json")
            self.assertEqual(resp.status_code, status.HTTP_201_CREATED, "Could not create test Account")
            account.id = resp.get_json()["id"]
            accounts.append(account)
        return accounts

    def test_read_account(self):
        """It should read a single Account"""
        account = self._create_accounts(1)[0]
        resp = self.client.get(f"{BASE_URL}/{account.id}", content_type="application/json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(data["id"], account.id)
        self.assertEqual(data["name"], account.name)
        self.assertEqual(data["email"], account.email)

    def test_read_account_not_found(self):
        """It should return 404 for an Account that does not exist"""
        resp = self.client.get(f"{BASE_URL}/0")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_account(self):
        """It should update an existing Account"""
        account = self._create_accounts(1)[0]
        data = account.serialize()
        data["name"] = "Updated Name"
        data["phone_number"] = "555-0100"
        resp = self.client.put(f"{BASE_URL}/{account.id}", json=data, content_type="application/json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        updated = resp.get_json()
        self.assertEqual(updated["name"], "Updated Name")
        self.assertEqual(updated["phone_number"], "555-0100")
        self.assertEqual(updated["id"], account.id)

    def test_update_account_not_found(self):
        """It should return 404 when updating an Account that does not exist"""
        data = AccountFactory().serialize()
        resp = self.client.put(f"{BASE_URL}/0", json=data, content_type="application/json")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_account_bad_data(self):
        """It should return 400 when the update data is invalid"""
        account = self._create_accounts(1)[0]
        resp = self.client.put(f"{BASE_URL}/{account.id}", json={"name": "No Email"}, content_type="application/json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_account_wrong_content_type(self):
        """It should return 415 when the update is not JSON"""
        account = self._create_accounts(1)[0]
        resp = self.client.put(f"{BASE_URL}/{account.id}", data="hello", content_type="text/plain")
        self.assertEqual(resp.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    def test_delete_account(self):
        """It should delete an Account"""
        account = self._create_accounts(1)[0]
        resp = self.client.delete(f"{BASE_URL}/{account.id}")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(len(resp.data), 0)
        resp = self.client.get(f"{BASE_URL}/{account.id}")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_account_not_found(self):
        """It should return 204 when deleting an Account that does not exist"""
        resp = self.client.delete(f"{BASE_URL}/0")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_list_accounts(self):
        """It should list all Accounts"""
        created = self._create_accounts(5)
        resp = self.client.get(BASE_URL)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(len(data), 5)
        self.assertEqual({a["id"] for a in data}, {a.id for a in created})

    def test_list_accounts_empty(self):
        """It should return an empty list when there are no Accounts"""
        resp = self.client.get(BASE_URL)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.get_json(), [])

    def test_security_headers(self):
        """It should send the Talisman security headers"""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        headers = {
            "X-Frame-Options": "SAMEORIGIN",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'self'; object-src 'none'",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }
        for key, value in headers.items():
            self.assertEqual(resp.headers.get(key), value)

    def test_http_is_redirected_to_https(self):
        """It should redirect plain HTTP requests to HTTPS"""
        resp = app.test_client().get("/health")
        self.assertEqual(resp.status_code, status.HTTP_302_FOUND)
        self.assertTrue(resp.headers["Location"].startswith("https://"))

    def test_cors_security(self):
        """It should allow cross-origin requests"""
        origin = "https://example.com"
        resp = self.client.get("/", headers={"Origin": origin})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn(resp.headers.get("Access-Control-Allow-Origin"), ("*", origin))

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
