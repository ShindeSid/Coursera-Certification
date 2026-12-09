"""
Flask CLI commands
"""
from service import app
from service.models import db


@app.cli.command("db-create")
def db_create():
    """Recreate all database tables (drops existing data)"""
    db.drop_all()
    db.create_all()
    db.session.commit()
