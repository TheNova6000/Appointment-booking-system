
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, TextAreaField, FileField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional
from wtforms.widgets import TextArea

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    name = StringField('Full Name', validators=[DataRequired()])
    is_doctor = BooleanField('Register as Doctor')
    submit = SubmitField('Register')

class DoctorProfileForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    specialization = StringField('Specialization', validators=[DataRequired()])
    hospital_id = SelectField('Hospital', coerce=int, validators=[DataRequired()])
    contact = StringField('Contact Information', validators=[DataRequired()])
    submit = SubmitField('Update Profile')

class AppointmentForm(FlaskForm):
    slot_id = SelectField('Available Slots', coerce=int, validators=[DataRequired()])
    notes = TextAreaField('Additional Notes', validators=[Optional()])
    submit = SubmitField('Book Appointment')

    def validate_slot_id(self, field):
        if field.data == 0:
            raise ValidationError('Please select a valid time slot')

class SearchForm(FlaskForm):
    specialization = StringField('Specialization', validators=[Optional()])
    hospital_name = StringField('Hospital Name', validators=[Optional()])
    location = StringField('Your Location (City or Address)', validators=[Optional()])
    submit = SubmitField('Search')
