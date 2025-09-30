
import os
from app import app
from models import db, User, Doctor, Hospital, Appointment
from werkzeug.security import generate_password_hash
from datetime import datetime, date, timedelta

def init_database():
    # Remove the existing database file if it exists
    db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'appointment.db')
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("Existing database removed.")
        except Exception as e:
            print(f"Error removing database: {e}")
            return

    with app.app_context():
        # Create tables
        db.create_all()
        print("Database tables created.")

        # Add sample hospitals
        hospitals = [
            Hospital(name="City General Hospital", address="123 Main St, City", city="City"),
            Hospital(name="Regional Medical Center", address="456 Oak Ave, Town", city="Town"),
            Hospital(name="University Hospital", address="789 University Blvd, Campus", city="Campus"),
            Hospital(name="Community Health Clinic", address="101 Health Way, Village", city="Village")
        ]

        for hospital in hospitals:
            db.session.add(hospital)

        db.session.commit()
        print("Sample hospitals added to the database.")

        # Create doctor users
        doctor_users_data = [
            {"username": "dr_smith", "email": "smith@example.com", "password": "password123"},
            {"username": "dr_jones", "email": "jones@example.com", "password": "password123"},
            {"username": "dr_williams", "email": "williams@example.com", "password": "password123"},
            {"username": "dr_brown", "email": "brown@example.com", "password": "password123"}
        ]

        doctor_users = []
        for user_data in doctor_users_data:
            # Check if user already exists
            existing_user = User.query.filter_by(email=user_data["email"]).first()
            if existing_user:
                print(f"User with email {user_data['email']} already exists. Skipping.")
                doctor_users.append(existing_user)
            else:
                new_user = User(
                    username=user_data["username"], 
                    email=user_data["email"], 
                    password_hash=generate_password_hash(user_data["password"], method='sha256'), 
                    is_doctor=True
                )
                doctor_users.append(new_user)
                db.session.add(new_user)

        try:
            db.session.commit()
            print("Sample doctors added to the database.")
        except Exception as e:
            db.session.rollback()
            print(f"Error adding doctors: {e}")

        # Create doctor profiles
        try:
            doctors_data = [
                {"user_id": doctor_users[0].id, "name": "Dr. John Smith", "specialization": "Cardiology", "hospital_id": 1, "contact": "555-0101"},
                {"user_id": doctor_users[1].id, "name": "Dr. Sarah Jones", "specialization": "Pediatrics", "hospital_id": 2, "contact": "555-0102"},
                {"user_id": doctor_users[2].id, "name": "Dr. Robert Williams", "specialization": "Orthopedics", "hospital_id": 3, "contact": "555-0103"},
                {"user_id": doctor_users[3].id, "name": "Dr. Emily Brown", "specialization": "Dermatology", "hospital_id": 4, "contact": "555-0104"}
            ]

            doctors = []
            for doctor_data in doctors_data:
                # Check if doctor profile already exists
                existing_doctor = Doctor.query.filter_by(user_id=doctor_data["user_id"]).first()
                if existing_doctor:
                    print(f"Doctor profile for user_id {doctor_data['user_id']} already exists. Skipping.")
                    doctors.append(existing_doctor)
                else:
                    new_doctor = Doctor(
                        user_id=doctor_data["user_id"],
                        name=doctor_data["name"],
                        specialization=doctor_data["specialization"],
                        hospital_id=doctor_data["hospital_id"],
                        contact=doctor_data["contact"]
                    )
                    doctors.append(new_doctor)
                    db.session.add(new_doctor)

            db.session.commit()
            print("Sample doctor profiles added to the database.")
        except Exception as e:
            db.session.rollback()
            print(f"Error adding doctor profiles: {e}")

        # Create patient users
        try:
            patient_users_data = [
                {"username": "patient1", "email": "patient1@example.com", "password": "password123"},
                {"username": "patient2", "email": "patient2@example.com", "password": "password123"},
                {"username": "patient3", "email": "patient3@example.com", "password": "password123"}
            ]

            patient_users = []
            for user_data in patient_users_data:
                # Check if user already exists by email or username
                existing_user_by_email = User.query.filter_by(email=user_data["email"]).first()
                existing_user_by_username = User.query.filter_by(username=user_data["username"]).first()

                if existing_user_by_email:
                    print(f"User with email {user_data['email']} already exists. Skipping.")
                    patient_users.append(existing_user_by_email)
                elif existing_user_by_username:
                    print(f"User with username {user_data['username']} already exists. Skipping.")
                    patient_users.append(existing_user_by_username)
                else:
                    new_user = User(
                        username=user_data["username"], 
                        email=user_data["email"], 
                        password_hash=generate_password_hash(user_data["password"], method='sha256'), 
                        is_doctor=False
                    )
                    patient_users.append(new_user)
                    db.session.add(new_user)

            db.session.commit()
            print("Sample patients added to the database.")
        except Exception as e:
            db.session.rollback()
            print(f"Error adding patients: {e}")

        # Create sample appointments
        today = date.today()
        # Calculate tomorrow's date safely
        tomorrow = today + timedelta(days=1)

        # Appointments for Dr. Smith
        appointment1 = Appointment(doctor_id=doctors[0].id, user_id=patient_users[0].id, date=today, 
                                 start_time=datetime.strptime("09:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("09:30", "%H:%M").time(), 
                                 is_booked=True, patient_name="Patient One", notes="Regular checkup")

        appointment2 = Appointment(doctor_id=doctors[0].id, date=today, 
                                 start_time=datetime.strptime("10:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("10:30", "%H:%M").time(), 
                                 is_booked=False, notes="Available slot")

        appointment3 = Appointment(doctor_id=doctors[0].id, user_id=patient_users[1].id, date=today, 
                                 start_time=datetime.strptime("11:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("11:30", "%H:%M").time(), 
                                 is_booked=True, patient_name="Patient Two", notes="Follow-up")

        # Appointments for Dr. Jones
        appointment4 = Appointment(doctor_id=doctors[1].id, user_id=patient_users[2].id, date=today, 
                                 start_time=datetime.strptime("14:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("14:30", "%H:%M").time(), 
                                 is_booked=True, patient_name="Patient Three", notes="Child checkup")

        appointment5 = Appointment(doctor_id=doctors[1].id, date=tomorrow, 
                                 start_time=datetime.strptime("15:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("15:30", "%H:%M").time(), 
                                 is_booked=False, notes="Available slot")

        # Appointments for Dr. Williams
        appointment6 = Appointment(doctor_id=doctors[2].id, user_id=patient_users[0].id, date=tomorrow, 
                                 start_time=datetime.strptime("11:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("11:30", "%H:%M").time(), 
                                 is_booked=True, patient_name="Patient One", notes="Knee examination")

        appointment7 = Appointment(doctor_id=doctors[2].id, date=tomorrow, 
                                 start_time=datetime.strptime("12:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("12:30", "%H:%M").time(), 
                                 is_booked=False, notes="Available slot")

        # Appointments for Dr. Brown
        appointment8 = Appointment(doctor_id=doctors[3].id, user_id=patient_users[1].id, date=today, 
                                 start_time=datetime.strptime("16:00", "%H:%M").time(), 
                                 end_time=datetime.strptime("16:30", "%H:%M").time(), 
                                 is_booked=True, patient_name="Patient Two", notes="Skin consultation")

        try:
            db.session.add_all([appointment1, appointment2, appointment3, appointment4, appointment5, 
                               appointment6, appointment7, appointment8])
            db.session.commit()
            print("Sample appointments added to the database.")
        except Exception as e:
            db.session.rollback()
            print(f"Error adding appointments: {e}")

        print("Database initialization completed successfully!")
        print("Login credentials:")
        print("Doctors:")
        print("  Username: dr_smith, Password: password123")
        print("  Username: dr_jones, Password: password123")
        print("  Username: dr_williams, Password: password123")
        print("  Username: dr_brown, Password: password123")
        print("Patients:")
        print("  Username: patient1, Password: password123")
        print("  Username: patient2, Password: password123")
        print("  Username: patient3, Password: password123")

if __name__ == "__main__":
    init_database()
