"""
Flask application factory for the Accounts service
"""
from flask import Flask
from flask_cors import CORS
from flask_talisman import Talisman
from service import config

app = Flask(__name__)
app.config.from_object(config)

talisman = Talisman(app)
CORS(app)

from service import routes, models
from service.common import error_handlers

models.init_db(app)
app.logger.info("Accounts service ready")
