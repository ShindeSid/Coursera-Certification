"""
Test cases for the logging setup
"""
import logging
import unittest
from flask import Flask
from service.common import log_handlers


class TestLogHandlers(unittest.TestCase):
    """Log handler tests"""

    def test_adopts_handlers_of_the_named_logger(self):
        """It should adopt the handlers of the named logger"""
        source = logging.getLogger("test.source")
        handler = logging.NullHandler()
        source.addHandler(handler)
        source.setLevel(logging.WARNING)
        flask_app = Flask("log-test")
        log_handlers.init_logging(flask_app, "test.source")
        self.assertIn(handler, flask_app.logger.handlers)
        self.assertEqual(flask_app.logger.level, logging.WARNING)
        self.assertFalse(flask_app.logger.propagate)
        source.removeHandler(handler)

    def test_keeps_defaults_without_handlers(self):
        """It should keep the default logging when the named logger has no handlers"""
        flask_app = Flask("log-test-empty")
        log_handlers.init_logging(flask_app, "test.missing")
        self.assertTrue(flask_app.logger.propagate)
