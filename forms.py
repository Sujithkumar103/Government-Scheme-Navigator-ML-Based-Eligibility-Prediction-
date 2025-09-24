from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, IntegerField, FloatField, SubmitField, BooleanField, ValidationError, DateField, HiddenField
from wtforms.validators import DataRequired, Email, Length, URL, NumberRange, Optional, EqualTo, Regexp
from flask_babel import lazy_gettext as _l
from datetime import datetime

class AdminLoginForm(FlaskForm):
    """Admin login form"""
    username = StringField(_l('Username'), validators=[DataRequired(), Length(min=3, max=64)])
    password = PasswordField(_l('Password'), validators=[DataRequired()])
    submit = SubmitField(_l('Login'))

class SchemeForm(FlaskForm):
    """Form for adding/editing government schemes"""
    name = StringField(_l('Scheme Name'), validators=[DataRequired(), Length(max=200)])
    scheme_type = SelectField(_l('Scheme Type'), validators=[DataRequired()], 
                              choices=[
                                  ('General', _l('General')),
                                  ('Female', _l('Female')),
                                  ('Agriculture', _l('Agriculture')),
                                  ('Education', _l('Education')),
                                  ('Healthcare', _l('Healthcare')),
                                  ('Housing', _l('Housing')),
                                  ('Business', _l('Business')),
                                  ('Employment', _l('Employment')),
                                  ('Pension', _l('Pension')),
                                  ('Disability', _l('Disability'))
                              ])
    description = TextAreaField(_l('Description'), validators=[DataRequired()])
    department = StringField(_l('Department'), validators=[DataRequired(), Length(max=200)])
    website = StringField(_l('Official Website'), validators=[DataRequired(), URL()])
    
    # Eligibility criteria
    eligibility_age_min = IntegerField(_l('Minimum Age'), validators=[DataRequired(), NumberRange(min=0, max=120)], default=0)
    eligibility_age_max = IntegerField(_l('Maximum Age'), validators=[DataRequired(), NumberRange(min=0, max=120)], default=100)
    eligibility_income_max = FloatField(_l('Maximum Annual Income (₹)'), validators=[DataRequired(), NumberRange(min=0)], default=0)
    
    eligibility_state = SelectField(_l('State'), validators=[DataRequired()], 
                                  choices=[
                                      ('All', _l('All States/UTs')),
                                      ('Andhra Pradesh', _l('Andhra Pradesh')),
                                      ('Arunachal Pradesh', _l('Arunachal Pradesh')),
                                      ('Assam', _l('Assam')),
                                      ('Bihar', _l('Bihar')),
                                      ('Chhattisgarh', _l('Chhattisgarh')),
                                      ('Goa', _l('Goa')),
                                      ('Gujarat', _l('Gujarat')),
                                      ('Haryana', _l('Haryana')),
                                      ('Himachal Pradesh', _l('Himachal Pradesh')),
                                      ('Jharkhand', _l('Jharkhand')),
                                      ('Karnataka', _l('Karnataka')),
                                      ('Kerala', _l('Kerala')),
                                      ('Madhya Pradesh', _l('Madhya Pradesh')),
                                      ('Maharashtra', _l('Maharashtra')),
                                      ('Manipur', _l('Manipur')),
                                      ('Meghalaya', _l('Meghalaya')),
                                      ('Mizoram', _l('Mizoram')),
                                      ('Nagaland', _l('Nagaland')),
                                      ('Odisha', _l('Odisha')),
                                      ('Punjab', _l('Punjab')),
                                      ('Rajasthan', _l('Rajasthan')),
                                      ('Sikkim', _l('Sikkim')),
                                      ('Tamil Nadu', _l('Tamil Nadu')),
                                      ('Telangana', _l('Telangana')),
                                      ('Tripura', _l('Tripura')),
                                      ('Uttar Pradesh', _l('Uttar Pradesh')),
                                      ('Uttarakhand', _l('Uttarakhand')),
                                      ('West Bengal', _l('West Bengal')),
                                      ('Andaman and Nicobar Islands', _l('Andaman and Nicobar Islands')),
                                      ('Chandigarh', _l('Chandigarh')),
                                      ('Dadra and Nagar Haveli and Daman and Diu', _l('Dadra and Nagar Haveli and Daman and Diu')),
                                      ('Delhi', _l('Delhi')),
                                      ('Jammu and Kashmir', _l('Jammu and Kashmir')),
                                      ('Ladakh', _l('Ladakh')),
                                      ('Lakshadweep', _l('Lakshadweep')),
                                      ('Puducherry', _l('Puducherry'))
                                  ])
    
    eligibility_marital_status = SelectField(_l('Marital Status'), validators=[DataRequired()], 
                                          choices=[
                                              ('Any', _l('Any')),
                                              ('Single', _l('Single')),
                                              ('Married', _l('Married')),
                                              ('Divorced', _l('Divorced')),
                                              ('Widowed', _l('Widowed'))
                                          ])
    
    # Additional details
    benefits = TextAreaField(_l('Benefits'), description=_l('Enter benefits, one per line'))
    documents_required = TextAreaField(_l('Documents Required'), description=_l('Enter required documents, one per line'))
    steps_to_apply = TextAreaField(_l('Steps to Apply'))
    
    submit = SubmitField(_l('Save Scheme'))

class UserDetailsForm(FlaskForm):
    """Form for users to enter their details for scheme eligibility"""
    name = StringField(_l('Full Name'), validators=[DataRequired()])
    state = SelectField(_l('State'), validators=[DataRequired()], 
                      choices=[
                          ('Andhra Pradesh', _l('Andhra Pradesh')),
                          ('Arunachal Pradesh', _l('Arunachal Pradesh')),
                          ('Assam', _l('Assam')),
                          ('Bihar', _l('Bihar')),
                          ('Chhattisgarh', _l('Chhattisgarh')),
                          ('Goa', _l('Goa')),
                          ('Gujarat', _l('Gujarat')),
                          ('Haryana', _l('Haryana')),
                          ('Himachal Pradesh', _l('Himachal Pradesh')),
                          ('Jharkhand', _l('Jharkhand')),
                          ('Karnataka', _l('Karnataka')),
                          ('Kerala', _l('Kerala')),
                          ('Madhya Pradesh', _l('Madhya Pradesh')),
                          ('Maharashtra', _l('Maharashtra')),
                          ('Manipur', _l('Manipur')),
                          ('Meghalaya', _l('Meghalaya')),
                          ('Mizoram', _l('Mizoram')),
                          ('Nagaland', _l('Nagaland')),
                          ('Odisha', _l('Odisha')),
                          ('Punjab', _l('Punjab')),
                          ('Rajasthan', _l('Rajasthan')),
                          ('Sikkim', _l('Sikkim')),
                          ('Tamil Nadu', _l('Tamil Nadu')),
                          ('Telangana', _l('Telangana')),
                          ('Tripura', _l('Tripura')),
                          ('Uttar Pradesh', _l('Uttar Pradesh')),
                          ('Uttarakhand', _l('Uttarakhand')),
                          ('West Bengal', _l('West Bengal')),
                          ('Andaman and Nicobar Islands', _l('Andaman and Nicobar Islands')),
                          ('Chandigarh', _l('Chandigarh')),
                          ('Dadra and Nagar Haveli and Daman and Diu', _l('Dadra and Nagar Haveli and Daman and Diu')),
                          ('Delhi', _l('Delhi')),
                          ('Jammu and Kashmir', _l('Jammu and Kashmir')),
                          ('Ladakh', _l('Ladakh')),
                          ('Lakshadweep', _l('Lakshadweep')),
                          ('Puducherry', _l('Puducherry'))
                      ])
    dob = StringField(_l('Date of Birth'), validators=[DataRequired()])
    age = IntegerField(_l('Age'), validators=[DataRequired(), NumberRange(min=0, max=120)])
    salary = FloatField(_l('Annual Income (₹)'), validators=[DataRequired(), NumberRange(min=0)])
    marital_status = SelectField(_l('Marital Status'), validators=[DataRequired()], 
                               choices=[
                                   ('Single', _l('Single')),
                                   ('Married', _l('Married')),
                                   ('Divorced', _l('Divorced')),
                                   ('Widowed', _l('Widowed'))
                               ])
    mobile = StringField(_l('Mobile Number'), validators=[DataRequired(), Length(min=10, max=10)])
    email = StringField(_l('Email Address'), validators=[DataRequired(), Email()])
    scheme_type = StringField(_l('Scheme Type'), validators=[Optional()])
    subscribe = BooleanField(_l('Subscribe to notifications'), default=False)
    
    submit = SubmitField(_l('Find Eligible Schemes'))

# Authentication Forms

class RegistrationForm(FlaskForm):
    """User registration form"""
    username = StringField(_l('Username'), validators=[
        DataRequired(),
        Length(min=3, max=64),
        Regexp('^[A-Za-z0-9_.]+$', message=_l('Username can only contain letters, numbers, dots and underscores'))
    ])
    email = StringField(_l('Email Address'), validators=[
        DataRequired(),
        Email(),
        Length(max=120)
    ])
    mobile = StringField(_l('Mobile Number'), validators=[
        DataRequired(),
        Length(min=10, max=10),
        Regexp('^[0-9]+$', message=_l('Mobile number should contain only digits'))
    ])
    aadhar_number = StringField(_l('Aadhar Number'), validators=[
        Optional(),
        Length(min=12, max=12),
        Regexp('^[0-9]+$', message=_l('Aadhar number should contain only digits'))
    ])
    password = PasswordField(_l('Password'), validators=[
        DataRequired(),
        Length(min=8, message=_l('Password must be at least 8 characters long'))
    ])
    confirm_password = PasswordField(_l('Confirm Password'), validators=[
        DataRequired(),
        EqualTo('password', message=_l('Passwords must match'))
    ])
    accept_tos = BooleanField(_l('I agree to the Terms of Service and Privacy Policy'), validators=[
        DataRequired(message=_l('You must accept the terms and conditions'))
    ])
    submit = SubmitField(_l('Register'))

class LoginForm(FlaskForm):
    """User login form"""
    email = StringField(_l('Email Address'), validators=[
        DataRequired(),
        Email()
    ])
    password = PasswordField(_l('Password'), validators=[DataRequired()])
    remember_me = BooleanField(_l('Remember Me'))
    submit = SubmitField(_l('Login'))

class ForgotPasswordForm(FlaskForm):
    """Forgot password form"""
    email = StringField(_l('Email Address'), validators=[
        DataRequired(),
        Email()
    ])
    submit = SubmitField(_l('Send Reset Link'))

class ResetPasswordForm(FlaskForm):
    """Reset password form"""
    password = PasswordField(_l('New Password'), validators=[
        DataRequired(),
        Length(min=8, message=_l('Password must be at least 8 characters long'))
    ])
    confirm_password = PasswordField(_l('Confirm New Password'), validators=[
        DataRequired(),
        EqualTo('password', message=_l('Passwords must match'))
    ])
    submit = SubmitField(_l('Reset Password'))

class VerifyEmailForm(FlaskForm):
    """Email verification form (only token is needed which comes in the URL)"""
    submit = SubmitField(_l('Verify Email'))

class RequestMobileOTPForm(FlaskForm):
    """Form to request mobile verification OTP"""
    submit = SubmitField(_l('Send OTP'))

class VerifyMobileForm(FlaskForm):
    """Mobile verification form with OTP"""
    otp = StringField(_l('OTP'), validators=[
        DataRequired(),
        Length(min=6, max=6),
        Regexp('^[0-9]+$', message=_l('OTP should contain only digits'))
    ])
    submit = SubmitField(_l('Verify'))

class VerifyAadharForm(FlaskForm):
    """Aadhar verification form"""
    aadhar_number = StringField(_l('Aadhar Number'), validators=[
        DataRequired(),
        Length(min=12, max=12),
        Regexp('^[0-9]+$', message=_l('Aadhar number should contain only digits'))
    ])
    submit = SubmitField(_l('Verify Aadhar'))

class ProfileForm(FlaskForm):
    """User profile form"""
    full_name = StringField(_l('Full Name'), validators=[DataRequired(), Length(max=100)])
    date_of_birth = DateField(_l('Date of Birth'), format='%Y-%m-%d', validators=[Optional()])
    gender = SelectField(_l('Gender'), choices=[
        ('', _l('Select Gender')),
        ('male', _l('Male')),
        ('female', _l('Female')),
        ('other', _l('Other')),
        ('prefer_not_to_say', _l('Prefer not to say'))
    ], validators=[Optional()])
    mobile = StringField(_l('Mobile Number'), validators=[
        DataRequired(),
        Length(min=10, max=10),
        Regexp('^[0-9]+$', message=_l('Mobile number should contain only digits'))
    ])
    email = StringField(_l('Email Address'), validators=[
        DataRequired(),
        Email()
    ])
    address = TextAreaField(_l('Address'), validators=[Optional(), Length(max=200)])
    state = SelectField(_l('State'), choices=[
        ('', _l('Select State')),
        ('Andhra Pradesh', _l('Andhra Pradesh')),
        ('Arunachal Pradesh', _l('Arunachal Pradesh')),
        ('Assam', _l('Assam')),
        ('Bihar', _l('Bihar')),
        ('Chhattisgarh', _l('Chhattisgarh')),
        ('Goa', _l('Goa')),
        ('Gujarat', _l('Gujarat')),
        ('Haryana', _l('Haryana')),
        ('Himachal Pradesh', _l('Himachal Pradesh')),
        ('Jharkhand', _l('Jharkhand')),
        ('Karnataka', _l('Karnataka')),
        ('Kerala', _l('Kerala')),
        ('Madhya Pradesh', _l('Madhya Pradesh')),
        ('Maharashtra', _l('Maharashtra')),
        ('Manipur', _l('Manipur')),
        ('Meghalaya', _l('Meghalaya')),
        ('Mizoram', _l('Mizoram')),
        ('Nagaland', _l('Nagaland')),
        ('Odisha', _l('Odisha')),
        ('Punjab', _l('Punjab')),
        ('Rajasthan', _l('Rajasthan')),
        ('Sikkim', _l('Sikkim')),
        ('Tamil Nadu', _l('Tamil Nadu')),
        ('Telangana', _l('Telangana')),
        ('Tripura', _l('Tripura')),
        ('Uttar Pradesh', _l('Uttar Pradesh')),
        ('Uttarakhand', _l('Uttarakhand')),
        ('West Bengal', _l('West Bengal')),
        ('Andaman and Nicobar Islands', _l('Andaman and Nicobar Islands')),
        ('Chandigarh', _l('Chandigarh')),
        ('Dadra and Nagar Haveli and Daman and Diu', _l('Dadra and Nagar Haveli and Daman and Diu')),
        ('Delhi', _l('Delhi')),
        ('Jammu and Kashmir', _l('Jammu and Kashmir')),
        ('Ladakh', _l('Ladakh')),
        ('Lakshadweep', _l('Lakshadweep')),
        ('Puducherry', _l('Puducherry'))
    ], validators=[Optional()])
    pincode = StringField(_l('Pincode'), validators=[
        Optional(),
        Length(min=6, max=6),
        Regexp('^[0-9]+$', message=_l('Pincode should contain only digits'))
    ])
    annual_income = FloatField(_l('Annual Income (₹)'), validators=[Optional(), NumberRange(min=0)])
    marital_status = SelectField(_l('Marital Status'), choices=[
        ('', _l('Select Marital Status')),
        ('Single', _l('Single')),
        ('Married', _l('Married')),
        ('Divorced', _l('Divorced')),
        ('Widowed', _l('Widowed'))
    ], validators=[Optional()])
    notifications = BooleanField(_l('Receive email notifications about new schemes'), default=True)
    submit = SubmitField(_l('Save Changes'))

class ChangePasswordForm(FlaskForm):
    """Change password form"""
    current_password = PasswordField(_l('Current Password'), validators=[DataRequired()])
    new_password = PasswordField(_l('New Password'), validators=[
        DataRequired(),
        Length(min=8, message=_l('Password must be at least 8 characters long'))
    ])
    confirm_password = PasswordField(_l('Confirm New Password'), validators=[
        DataRequired(),
        EqualTo('new_password', message=_l('Passwords must match'))
    ])
    submit = SubmitField(_l('Change Password'))