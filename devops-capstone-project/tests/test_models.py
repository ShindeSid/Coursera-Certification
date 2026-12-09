"""
Test cases for the Account model
"""
import unittest
from datetime import date
from service import app
from service.models import Account, DataValidationError, db
from tests.factories import AccountFactory


class TestAccountModel(unittest.TestCase):
    """Account model tests"""

    @classmethod
    def setUpClass(cls):
        """Runs once before the test suite"""
        app.config["TESTING"] = True
        app.logger.setLevel("CRITICAL")

    def setUp(self):
        """Start every test with an empty table"""
        db.session.query(Account).delete()
        db.session.commit()

    def tearDown(self):
        """Release the session after each test"""
        db.session.remove()

    def test_create_an_account(self):
        """It should create an Account and assign an id"""
        account = AccountFactory()
        account.create()
        self.assertIsNotNone(account.id)
        self.assertEqual(len(Account.query.all()), 1)

    def test_read_an_account(self):
        """It should find an Account by id"""
        account = AccountFactory()
        account.create()
        found = Account.find(account.id)
        self.assertEqual(found.id, account.id)
        self.assertEqual(found.name, account.name)

    def test_find_by_name(self):
        """It should find Accounts by name"""
        account = AccountFactory(name="Grace Hopper")
        account.create()
        AccountFactory(name="Someone Else").create()
        found = Account.find_by_name("Grace Hopper").all()
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].id, account.id)

    def test_find_missing_account(self):
        """It should return None for an id that does not exist"""
        self.assertIsNone(Account.find(0))

    def test_update_an_account(self):
        """It should update an Account"""
        account = AccountFactory()
        account.create()
        account.email = "updated@example.com"
        account.update()
        found = Account.find(account.id)
        self.assertEqual(found.email, "updated@example.com")

    def test_update_without_id(self):
        """It should refuse to update an Account that was never saved"""
        account = AccountFactory()
        account.id = None
        self.assertRaises(DataValidationError, account.update)

    def test_delete_an_account(self):
        """It should delete an Account"""
        account = AccountFactory()
        account.create()
        self.assertEqual(len(Account.query.all()), 1)
        account.delete()
        self.assertEqual(len(Account.query.all()), 0)

    def test_list_all_accounts(self):
        """It should list all Accounts"""
        self.assertEqual(Account.all(), [])
        for _ in range(3):
            AccountFactory().create()
        self.assertEqual(len(Account.all()), 3)

    def test_repr(self):
        """It should describe the account in its repr"""
        account = AccountFactory(name="Ada Lovelace")
        self.assertIn("Ada Lovelace", repr(account))

    def test_serialize_an_account(self):
        """It should serialize an Account to a dict"""
        account = AccountFactory()
        account.create()
        data = account.serialize()
        self.assertEqual(data["id"], account.id)
        self.assertEqual(data["name"], account.name)
        self.assertEqual(data["email"], account.email)
        self.assertEqual(data["address"], account.address)
        self.assertEqual(data["phone_number"], account.phone_number)
        self.assertEqual(data["date_joined"], str(account.date_joined))

    def test_deserialize_an_account(self):
        """It should deserialize a dict into an Account"""
        data = AccountFactory().serialize()
        account = Account()
        account.deserialize(data)
        self.assertEqual(account.name, data["name"])
        self.assertEqual(account.email, data["email"])
        self.assertEqual(account.date_joined, date.fromisoformat(data["date_joined"]))

    def test_deserialize_without_date_uses_today(self):
        """It should default date_joined to today"""
        data = AccountFactory().serialize()
        del data["date_joined"]
        account = Account()
        account.deserialize(data)
        self.assertEqual(account.date_joined, date.today())

    def test_deserialize_missing_data(self):
        """It should reject data with a missing required field"""
        account = Account()
        self.assertRaises(DataValidationError, account.deserialize, {"name": "No Email"})

    def test_deserialize_bad_data(self):
        """It should reject data that is not a dict"""
        account = Account()
        self.assertRaises(DataValidationError, account.deserialize, "not a dict")

    def test_deserialize_bad_date(self):
        """It should reject a date that is not ISO formatted"""
        data = AccountFactory().serialize()
        data["date_joined"] = "yesterday"
        account = Account()
        self.assertRaises(DataValidationError, account.deserialize, data)
