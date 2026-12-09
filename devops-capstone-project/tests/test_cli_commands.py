"""
Test cases for the Flask CLI commands
"""
from unittest import TestCase
from unittest.mock import patch
from service import app
from service.common.cli_commands import db_create


class TestFlaskCLI(TestCase):
    """Flask CLI command tests"""

    def setUp(self):
        """Runs before each test"""
        self.runner = app.test_cli_runner()

    @patch("service.common.cli_commands.db")
    def test_db_create(self, db_mock):
        """It should call the db-create command"""
        result = self.runner.invoke(db_create)
        self.assertEqual(result.exit_code, 0)
        db_mock.drop_all.assert_called_once()
        db_mock.create_all.assert_called_once()
