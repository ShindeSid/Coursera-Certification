"""
Flask application factory for the Accounts service
"""
from flask import Flask
from service import config

app = Flask(__name__)
app.config.from_object(config)

from service import routes, models
from service.common import error_handlers

models.init_db(app)
app.logger.info("Accounts service ready")
