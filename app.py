
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from forms import LoginForm, RegistrationForm, DoctorProfileForm, AppointmentForm, SearchForm
from models import db, User, Doctor, Appointment, Hospital
from datetime import datetime, date
import pandas as pd
import os
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///appointment.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Create upload folder if it doesn't exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('index.html')


@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

@app.route('/save_dark_mode_session', methods=['POST'])
def save_dark_mode_session():
    data = request.get_json()
    dark_mode = data.get('dark_mode')
    
    # Save dark mode preference in session
    session['dark_mode'] = dark_mode
    
    return jsonify({'success': True})



@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            if user.is_doctor:
                return redirect(url_for('doctor_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Username already exists')
            return render_template('register.html', form=form)

        hashed_password = generate_password_hash(form.password.data, method='sha256')
        new_user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=hashed_password,
            is_doctor=form.is_doctor.data
        )
        db.session.add(new_user)
        db.session.commit()

        if form.is_doctor.data:
            # Create doctor profile
            new_doctor = Doctor(
                user_id=new_user.id,
                name=form.name.data,
                specialization='',
                hospital_id=None,
                contact=''
            )
            db.session.add(new_doctor)
            db.session.commit()
            flash('Doctor registration successful! Please complete your profile.')
            return redirect(url_for('doctor_profile'))
        else:
            flash('User registration successful! Please login.')
            return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    if current_user.is_doctor:
        flash('Access denied. This page is for patients only.')
        return redirect(url_for('doctor_dashboard'))

    # Get all appointments for this user
    appointments = Appointment.query.filter_by(user_id=current_user.id).all()

    # Ensure the database is properly synchronized
    db.session.commit()

    from datetime import date
    return render_template('user_dashboard.html', appointments=appointments, now=date.today())

@app.route('/doctor/dashboard')
@login_required
def doctor_dashboard():
    if not current_user.is_doctor:
        flash('Access denied. This page is for doctors only.')
        return redirect(url_for('user_dashboard'))

    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return redirect(url_for('doctor_profile'))

    # Get all appointments for this doctor
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()

    # Ensure the database is properly synchronized
    db.session.commit()

    from datetime import date
    return render_template('doctor_dashboard.html', appointments=appointments, doctor=doctor, now=date.today())

@app.route('/doctor/profile', methods=['GET', 'POST'])
@login_required
def doctor_profile():
    if not current_user.is_doctor:
        flash('Access denied. This page is for doctors only.')
        return redirect(url_for('user_dashboard'))

    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    form = DoctorProfileForm(obj=doctor)

    # Populate hospital choices
    hospitals = Hospital.query.all()
    form.hospital_id.choices = [(h.id, h.name) for h in hospitals]

    if form.validate_on_submit():
        doctor.name = form.name.data
        doctor.specialization = form.specialization.data
        doctor.hospital_id = form.hospital_id.data
        doctor.contact = form.contact.data
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('doctor_dashboard'))

    return render_template('doctor_profile.html', form=form)

@app.route('/doctor/upload_schedule', methods=['POST'])
@login_required
def upload_schedule():
    if not current_user.is_doctor:
        return jsonify({'success': False, 'message': 'Access denied'})

    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({'success': False, 'message': 'Doctor profile not found'})

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file uploaded'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'})

    if file and file.filename.endswith('.xlsx'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            # Process the Excel file
            df = pd.read_excel(filepath)

            # Expected columns: Date, Time Slot
            for _, row in df.iterrows():
                # Handle date - could be a string or datetime object
                if isinstance(row['Date'], str):
                    date_str = row['Date']
                else:
                    date_str = row['Date'].strftime('%Y-%m-%d')

                # Handle time slot - could be a string or datetime object
                if isinstance(row['Time Slot'], str):
                    time_slot = row['Time Slot']
                else:
                    # If it's a datetime object, format it as HH:MM
                    time_slot = row['Time Slot'].strftime('%H:%M')

                # Get patient information if available
                patient_name = str(row.get('Patient Name', '')) if 'Patient Name' in row else ''
                status = str(row.get('Status', '')).lower() if 'Status' in row else ''
                notes = str(row.get('Doctor\'s Note', '')) if 'Doctor\'s Note' in row else ''

                # Parse time slot (handling formats like "09:00-10:00" or "09:00 - 10:00")
                try:
                    # First try splitting with space-hyphen-space
                    time_parts = time_slot.split(' - ')
                    if len(time_parts) != 2:
                        # If that fails, try splitting with just hyphen
                        time_parts = time_slot.split('-')
                        if len(time_parts) != 2:
                            raise ValueError("Time slot should be in format 'HH:MM-HH:MM' or 'HH:MM - HH:MM'")

                    start_time = time_parts[0].strip()
                    end_time = time_parts[1].strip()

                    # Convert to datetime objects
                    # Try different date formats
                    date_formats = ['%Y-%m-%d', '%d-%b-%y', '%d/%m/%Y', '%m/%d/%Y']
                    date_obj = None

                    for fmt in date_formats:
                        try:
                            date_obj = datetime.strptime(date_str, fmt).date()
                            break
                        except ValueError:
                            pass

                    if date_obj is None:
                        raise ValueError(f"Could not parse date: {date_str}")

                    start_time_obj = datetime.strptime(start_time, '%H:%M').time()
                    end_time_obj = datetime.strptime(end_time, '%H:%M').time()
                except Exception as e:
                    return jsonify({'success': False, 'message': f'Error parsing time slot "{time_slot}": {str(e)}'})

                # Determine if the appointment is booked based on status
                is_booked = status == 'booked'

                # Check if an appointment with the same date and time already exists
                existing_appointment = Appointment.query.filter_by(
                    doctor_id=doctor.id,
                    date=date_obj,
                    start_time=start_time_obj,
                    end_time=end_time_obj
                ).first()

                if existing_appointment:
                    # Update the existing appointment instead of creating a new one
                    existing_appointment.is_booked = is_booked
                    existing_appointment.patient_name = patient_name if is_booked else ''
                    existing_appointment.notes = notes
                else:
                    # Create appointment slot
                    appointment = Appointment(
                        doctor_id=doctor.id,
                        date=date_obj,
                        start_time=start_time_obj,
                        end_time=end_time_obj,
                        is_booked=is_booked,
                        patient_name=patient_name if is_booked else '',
                        notes=notes
                    )
                    db.session.add(appointment)

            db.session.commit()
            return jsonify({'success': True, 'message': 'Schedule uploaded successfully'})
        except Exception as e:
            return jsonify({'success': False, 'message': f'Error processing file: {str(e)}'})
    else:
        return jsonify({'success': False, 'message': 'Invalid file format. Please upload an Excel file (.xlsx)'})

@app.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    if current_user.is_doctor:
        flash('Access denied. This page is for patients only.')
        return redirect(url_for('doctor_dashboard'))

    form = SearchForm()
    doctors = []

    if form.validate_on_submit():
        specialization = form.specialization.data
        hospital_name = form.hospital_name.data
        location = form.location.data

        # Base query
        query = Doctor.query.join(User).join(Hospital)

        if specialization:
            query = query.filter(Doctor.specialization.ilike(f'%{specialization}%'))

        if hospital_name:
            query = query.filter(Hospital.name.ilike(f'%{hospital_name}%'))

        doctors_result = query.all()

        # Filter by location if provided
        if location:
            geolocator = Nominatim(user_agent="appointment_app")
            try:
                user_location = geolocator.geocode(location)
                if user_location:
                    user_coords = (user_location.latitude, user_location.longitude)

                    # Calculate distances and filter
                    filtered_doctors = []
                    for doctor in doctors_result:
                        if doctor.hospital:
                            hospital_location = geolocator.geocode(doctor.hospital.address)
                            if hospital_location:
                                hospital_coords = (hospital_location.latitude, hospital_location.longitude)
                                distance = geodesic(user_coords, hospital_coords).kilometers

                                # Add distance to doctor object for display
                                doctor.distance = distance

                                # Filter doctors within 10km
                                if distance <= 10:
                                    filtered_doctors.append(doctor)

                    doctors = filtered_doctors
                else:
                    doctors = doctors_result
            except Exception as e:
                flash(f'Error calculating distances: {str(e)}')
                doctors = doctors_result
        else:
            doctors = doctors_result

    return render_template('search.html', form=form, doctors=doctors)

@app.route('/book_appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
def book_appointment(doctor_id):
    if current_user.is_doctor:
        flash('Access denied. This page is for patients only.')
        return redirect(url_for('doctor_dashboard'))

    doctor = Doctor.query.get_or_404(doctor_id)
    form = AppointmentForm()

    # Get available appointment slots
    available_slots = Appointment.query.filter_by(
        doctor_id=doctor_id,
        is_booked=False
    ).order_by(Appointment.date, Appointment.start_time).all()

    # Format slots for display
    slot_choices = []
    for slot in available_slots:
        date_str = slot.date.strftime('%Y-%m-%d')
        time_str = f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}"
        slot_choices.append((slot.id, f"{date_str} at {time_str}"))

    # Add a default empty choice
    if slot_choices:
        slot_choices.insert(0, (0, "Select a time slot"))

    form.slot_id.choices = slot_choices

    if form.validate_on_submit():
        slot_id = form.slot_id.data

        # Check if a valid slot was selected
        if slot_id == 0:
            flash('Please select a valid time slot')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))

        appointment = Appointment.query.get(slot_id)

        if appointment and not appointment.is_booked:
            appointment.user_id = current_user.id
            appointment.is_booked = True
            appointment.notes = form.notes.data
            db.session.commit()
            flash('Appointment booked successfully!')
            return redirect(url_for('user_dashboard'))
        else:
            flash('Selected slot is no longer available')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))
    else:
        # Form validation failed
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{getattr(form, field).label.text}: {error}")

    return render_template('book_appointment.html', form=form, doctor=doctor)

@app.route('/cancel_appointment/<int:appointment_id>', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    # Check if the appointment belongs to the current user
    if appointment.user_id != current_user.id:
        flash('Access denied. You can only cancel your own appointments.')
        return redirect(url_for('user_dashboard'))

    # Check if the appointment is in the future
    if appointment.date < datetime.now().date():
        flash('You cannot cancel past appointments.')
        return redirect(url_for('user_dashboard'))

    # Reset the appointment
    appointment.user_id = None
    appointment.is_booked = False
    appointment.patient_name = None
    appointment.notes = None

    # Commit changes to the database
    db.session.commit()

    # Force refresh to ensure data is synchronized
    db.session.expire_all()

    flash('Your appointment has been cancelled successfully.')
    return redirect(url_for('user_dashboard'))

@app.route('/delete_appointment/<int:appointment_id>', methods=['POST'])
@login_required
def delete_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    # Check if the appointment belongs to the current doctor
    if appointment.doctor_id != current_user.doctor.id:
        flash('Access denied. You can only delete your own appointment slots.')
        return redirect(url_for('doctor_dashboard'))

    # Delete the appointment
    db.session.delete(appointment)
    db.session.commit()

    flash('Appointment slot has been deleted successfully.')
    return redirect(url_for('doctor_dashboard'))

@app.route('/download_schedule_template')
@login_required
def download_schedule_template():
    if not current_user.is_doctor:
        flash('Access denied. This page is for doctors only.')
        return redirect(url_for('user_dashboard'))

    # Create a simple template Excel file
    data = {
        'Date': ['2023-05-01', '2023-05-02'],
        'Time Slot': ['09:00 - 10:00', '14:00 - 15:00'],
        'Patient Name': ['', ''],
        'Status': ['Available', 'Available'],
        'Doctor\'s Note': ['', '']
    }
    df = pd.DataFrame(data)

    template_path = os.path.join(app.config['UPLOAD_FOLDER'], 'schedule_template.xlsx')
    df.to_excel(template_path, index=False)

    return send_file(template_path, as_attachment=True)

# Initialize database
def create_tables():
    with app.app_context():
        db.create_all()

        # Create a default hospital if none exists
        if not Hospital.query.first():
            hospital = Hospital(name="General Hospital", address="123 Main St, City")
        db.session.add(hospital)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=False)
