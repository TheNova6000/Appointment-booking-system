
from app import app, db
from models import Doctor, Appointment

with app.app_context():
    # Get all doctors
    doctors = Doctor.query.all()

    for doctor in doctors:
        print(f"Doctor: {doctor.name} (ID: {doctor.id})")

        # Get available appointment slots for this doctor
        available_slots = Appointment.query.filter_by(
            doctor_id=doctor.id,
            is_booked=False
        ).order_by(Appointment.date, Appointment.start_time).all()

        if available_slots:
            print("Available slots:")
            for slot in available_slots:
                date_str = slot.date.strftime('%Y-%m-%d')
                time_str = f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}"
                print(f"  - ID: {slot.id}, Date: {date_str}, Time: {time_str}")
        else:
            print("No available slots")

        print("-" * 50)
