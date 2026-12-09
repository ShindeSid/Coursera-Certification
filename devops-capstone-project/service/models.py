"""
Database setup shared by all models
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class DataValidationError(Exception):
    """Used for data validation errors when deserializing"""


def init_db(app):
    """Bind the database to the Flask app and create any missing tables"""
    db.init_app(app)
    app.app_context().push()
    db.create_all()
