
from app import app, db
from models import Doctor, Appointment
from collections import defaultdict

with app.app_context():
    # Get all doctors
    doctors = Doctor.query.all()

    for doctor in doctors:
        print(f"Processing appointments for Dr. {doctor.name}")

        # Get all appointments for this doctor
        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()

        # Group appointments by date and time
        appointment_groups = defaultdict(list)
        for appointment in appointments:
            key = (appointment.date, appointment.start_time, appointment.end_time)
            appointment_groups[key].append(appointment)

        # For each group of duplicates, keep the first one and delete the rest
        for key, group in appointment_groups.items():
            if len(group) > 1:
                print(f"Found {len(group)} duplicates for {key[0]} {key[1]}-{key[2]}")

                # Keep the first appointment
                keep_appointment = group[0]

                # Delete the rest
                for appointment in group[1:]:
                    db.session.delete(appointment)

                print(f"Kept appointment ID {keep_appointment.id}, deleted {len(group)-1} duplicates")

        db.session.commit()

    print("Cleanup completed!")
