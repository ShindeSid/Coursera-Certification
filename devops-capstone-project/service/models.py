"""
Account model and database setup
"""
import logging
from datetime import date
from flask_sqlalchemy import SQLAlchemy

logger = logging.getLogger("flask.app")

db = SQLAlchemy()


class DataValidationError(Exception):
    """Used for data validation errors when deserializing"""


class Account(db.Model):
    """A customer account"""

    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    email = db.Column(db.String(64), nullable=False)
    address = db.Column(db.String(256), nullable=False)
    phone_number = db.Column(db.String(32), nullable=True)
    date_joined = db.Column(db.Date(), nullable=False, default=date.today)

    def __repr__(self):
        return f"<Account {self.name} id=[{self.id}]>"

    def create(self):
        """Save the account to the database"""
        logger.info("Creating %s", self.name)
        db.session.add(self)
        db.session.commit()

    def update(self):
        """Save changes to an existing account"""
        logger.info("Saving %s", self.name)
        if not self.id:
            raise DataValidationError("Update called with empty ID field")
        db.session.commit()

    def delete(self):
        """Remove the account from the database"""
        logger.info("Deleting %s", self.name)
        db.session.delete(self)
        db.session.commit()

    @classmethod
    def find_by_name(cls, name):
        """Return a query for the accounts with the given name"""
        logger.info("Looking up accounts named %s", name)
        return cls.query.filter(cls.name == name)

    @classmethod
    def all(cls):
        """Return every Account"""
        logger.info("Listing all accounts")
        return cls.query.all()

    @classmethod
    def find(cls, account_id):
        """Find an Account by its id, or return None"""
        logger.info("Looking up account id %s", account_id)
        return cls.query.get(account_id)

    def serialize(self):
        """Convert the account to a dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "address": self.address,
            "phone_number": self.phone_number,
            "date_joined": self.date_joined.isoformat(),
        }

    def deserialize(self, data):
        """Fill the account from a dictionary

        Raises DataValidationError when a required field is missing or malformed.
        """
        try:
            self.name = data["name"]
            self.email = data["email"]
            self.address = data["address"]
            self.phone_number = data.get("phone_number")
            joined = data.get("date_joined")
            self.date_joined = date.fromisoformat(joined) if joined else date.today()
        except KeyError as error:
            raise DataValidationError("Invalid Account: missing " + error.args[0]) from error
        except (TypeError, AttributeError, ValueError) as error:
            raise DataValidationError("Invalid Account: bad or malformed data") from error
        return self


def init_db(app):
    """Bind the database to the Flask app and create any missing tables"""
    db.init_app(app)
    app.app_context().push()
    db.create_all()
