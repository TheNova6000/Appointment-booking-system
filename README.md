
# Doctor Appointment Booking System

A web application that allows doctors to manage their appointment schedules and patients to book appointments with doctors near them.

## Features

- Separate login for doctors and patients
- Doctors can upload their availability schedules in Excel format
- Patients can search for doctors by specialization, hospital, or location
- Location-based search to find doctors near the patient
- Easy appointment booking system

## Requirements

- Python 3.8+
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- pandas
- openpyxl
- geopy

## Installation

1. Clone the repository
2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Setup

1. Initialize the database:
   ```
   python init_db.py
   ```
   This will create the database tables and add some sample data.

2. Run the application:
   ```
   python app.py
   ```

3. Open your web browser and go to `http://localhost:5000`

## Usage

### For Doctors

1. Register as a doctor on the registration page
2. Complete your profile by adding your specialization, hospital, and contact information
3. Download the schedule template from your dashboard
4. Fill in your available time slots in the Excel file
5. Upload the schedule file to make those slots available for booking
6. View your appointments and patient information on your dashboard

### For Patients

1. Register as a patient on the registration page
2. Search for doctors by specialization, hospital name, or location
3. View doctor profiles and available appointment slots
4. Book an appointment at a convenient time
5. View your upcoming and past appointments on your dashboard

## Sample Login Credentials

After initializing the database, you can use these sample credentials:

### Doctor Accounts:
- Username: dr_smith, Password: password123
- Username: dr_jones, Password: password123
- Username: dr_williams, Password: password123
- Username: dr_brown, Password: password123

### Patient Account:
- Username: patient1, Password: password123

## File Structure

- `app.py` - Main application file
- `forms.py` - Form classes for validation
- `models.py` - Database models
- `init_db.py` - Database initialization script
- `requirements.txt` - Required packages
- `templates/` - HTML templates
  - `base.html` - Base template with navigation
  - `index.html` - Home page
  - `login.html` - Login page
  - `register.html` - Registration page
  - `user_dashboard.html` - Patient dashboard
  - `doctor_dashboard.html` - Doctor dashboard
  - `doctor_profile.html` - Doctor profile management
  - `search.html` - Doctor search page
  - `book_appointment.html` - Appointment booking page
- `uploads/` - Directory for uploaded schedule files (created automatically)
