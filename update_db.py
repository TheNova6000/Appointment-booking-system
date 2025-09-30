
from app import app, db
from models import Appointment

with app.app_context():
    # Drop the appointments table
    Appointment.__table__.drop(db.engine)

    # Recreate the table with the new schema
    Appointment.__table__.create(db.engine)

    print("Database schema updated successfully!")
