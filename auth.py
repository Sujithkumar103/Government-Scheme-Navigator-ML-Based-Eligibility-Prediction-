import logging
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_babel import gettext as _

from app import db
from models import User, OTPVerification
from forms import (
    RegistrationForm, LoginForm, VerifyEmailForm, VerifyMobileForm, VerifyAadharForm,
    ForgotPasswordForm, ResetPasswordForm, ProfileForm, ChangePasswordForm, RequestMobileOTPForm
)
from utils import (
    send_verification_email, send_password_reset_email,
    send_mobile_verification_otp, verify_mobile_otp, verify_aadhar
)
from config import LANGUAGES

# Configure logger
logger = logging.getLogger(__name__)

# Create auth blueprint with static folder
auth_bp = Blueprint('auth', __name__, static_folder='static')

@auth_bp.context_processor
def inject_languages():
    return dict(languages=LANGUAGES)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('routes.index'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        try:
            # Check if user already exists
            if User.query.filter_by(email=form.email.data).first():
                flash(_('Email address already registered.'), 'danger')
                return render_template('auth/register.html', form=form, title=_('Register'))
                
            if User.query.filter_by(username=form.username.data).first():
                flash(_('Username already taken.'), 'danger')
                return render_template('auth/register.html', form=form, title=_('Register'))
            
            # Create new user
            user = User(
                username=form.username.data,
                email=form.email.data,
                mobile=form.mobile.data,
                password_hash=generate_password_hash(form.password.data),
                created_at=datetime.utcnow()
            )
            
            # Save user to database
            db.session.add(user)
            db.session.commit()
            
            # Send verification email
            send_verification_email(user)
            
            # Success message
            flash(_('Registration successful! Please check your email to verify your account.'), 'success')
            
            # Redirect to verification prompt
            return redirect(url_for('auth.verify_email_prompt'))
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Registration error: {str(e)}")
            flash(_('An error occurred during registration. Please try again.'), 'danger')
    
    return render_template('auth/register.html', form=form, title=_('Register'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('routes.index'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # Find user by email
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and check_password_hash(user.password_hash, form.password.data):
            # Log user in
            login_user(user, remember=form.remember_me.data)
            
            # Update last login timestamp
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # Check if email is verified
            if not user.email_verified:
                flash(_('Please verify your email address before continuing.'), 'warning')
                return redirect(url_for('auth.verify_email_prompt'))
            
            # Check if mobile is verified
            if not user.mobile_verified:
                flash(_('Please verify your mobile number before continuing.'), 'warning')
                return redirect(url_for('auth.verify_mobile_prompt'))
            
            # Redirect to next page or default
            next_page = request.args.get('next')
            if not next_page or next_page.startswith('//'):
                next_page = url_for('routes.index')
            
            return redirect(next_page)
        else:
            flash(_('Invalid email or password'), 'danger')
    
    return render_template('auth/login.html', form=form, title=_('Login'))

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash(_('You have been logged out.'), 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/verify-email-prompt')
@login_required
def verify_email_prompt():
    if current_user.email_verified:
        flash(_('Your email is already verified!'), 'info')
        return redirect(url_for('routes.index'))
    
    return render_template('auth/verify_email.html', title=_('Verify Your Email'))

@auth_bp.route('/verify-email/<token>')
def verify_email(token):
    # Verify token and get user
    user = User.verify_email_token(token)
    if not user:
        flash(_('Invalid or expired verification link.'), 'danger')
        return redirect(url_for('auth.login'))
    
    # Mark email as verified
    user.email_verified = True
    db.session.commit()
    
    # Log user in if not already logged in
    if not current_user.is_authenticated:
        login_user(user)
    
    flash(_('Email verified successfully!'), 'success')
    
    # Redirect based on verification status
    if not user.mobile_verified:
        return redirect(url_for('auth.verify_mobile_prompt'))
    else:
        return redirect(url_for('routes.index'))

@auth_bp.route('/resend-verification-email', methods=['GET', 'POST'])
@login_required
def resend_verification_email():
    if current_user.email_verified:
        flash(_('Your email is already verified!'), 'info')
        return redirect(url_for('routes.index'))
    
    if request.method == 'POST':
        if send_verification_email(current_user):
            flash(_('Verification email sent. Please check your inbox.'), 'success')
        else:
            flash(_('Failed to send verification email. Please try again later.'), 'danger')
        
        return redirect(url_for('auth.verify_email_prompt'))
    
    return render_template('auth/verify_email.html', 
                          email=current_user.email,
                          title=_('Resend Verification Email'))

@auth_bp.route('/verify-mobile-prompt', methods=['GET', 'POST'])
@login_required
def verify_mobile_prompt():
    if current_user.mobile_verified:
        flash(_('Your mobile number is already verified!'), 'info')
        return redirect(url_for('routes.index'))
    
    form = RequestMobileOTPForm()
    
    if form.validate_on_submit():
        if send_mobile_verification_otp(current_user):
            flash(_('OTP sent to your mobile number.'), 'success')
            return redirect(url_for('auth.verify_mobile'))
        else:
            flash(_('Failed to send OTP. Please try again later.'), 'danger')
    
    return render_template('auth/verify_mobile.html', 
                          form=form,
                          mobile=current_user.mobile,
                          step='send_otp',
                          title=_('Verify Your Mobile'))

@auth_bp.route('/verify-mobile', methods=['GET', 'POST'])
@login_required
def verify_mobile():
    if current_user.mobile_verified:
        flash(_('Your mobile number is already verified!'), 'info')
        return redirect(url_for('routes.index'))
    
    form = VerifyMobileForm()
    
    if form.validate_on_submit():
        success, message = verify_mobile_otp(current_user, form.otp.data)
        
        if success:
            flash(_('Mobile number verified successfully!'), 'success')
            
            # After mobile verification, redirect to verification success
            # which gives an option to add Aadhar (optional)
            return redirect(url_for('auth.verification_success'))
        else:
            flash(_(message), 'danger')
    
    return render_template('auth/verify_mobile.html', 
                          form=form,
                          mobile=current_user.mobile,
                          step='verify_otp',
                          title=_('Verify Your Mobile'))

@auth_bp.route('/add-aadhar', methods=['GET', 'POST'])
@login_required
def add_aadhar():
    if current_user.aadhar_verified:
        flash(_('Your Aadhar is already verified!'), 'info')
        return redirect(url_for('routes.index'))
    
    form = VerifyAadharForm()
    
    if form.validate_on_submit():
        success, message = verify_aadhar(current_user, form.aadhar_number.data)
        
        if success:
            flash(_('Aadhar verification successful!'), 'success')
            return redirect(url_for('routes.index'))
        else:
            flash(_(message), 'danger')
    
    return render_template('auth/verify_aadhar.html', 
                          form=form,
                          title=_('Verify Your Aadhar'))

@auth_bp.route('/verification-success')
@login_required
def verification_success():
    # Show verification success page with option to add Aadhar
    return render_template('auth/verification_success.html', 
                          aadhar_verified=current_user.aadhar_verified,
                          title=_('Verification Success'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('routes.index'))
    
    form = ForgotPasswordForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user:
            if send_password_reset_email(user):
                flash(_('Password reset instructions have been sent to your email.'), 'success')
            else:
                flash(_('Failed to send password reset email. Please try again later.'), 'danger')
        else:
            # Don't reveal whether email exists for security reasons
            flash(_('If this email is registered, password reset instructions will be sent.'), 'info')
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html', form=form, title=_('Forgot Password'))

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('routes.index'))
    
    # Verify token and get user
    user = User.verify_reset_password_token(token)
    if not user:
        flash(_('Invalid or expired password reset link.'), 'danger')
        return redirect(url_for('auth.forgot_password'))
    
    form = ResetPasswordForm()
    
    if form.validate_on_submit():
        # Update password
        user.password_hash = generate_password_hash(form.password.data)
        db.session.commit()
        
        flash(_('Your password has been reset. You can now log in with your new password.'), 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password.html', form=form, title=_('Reset Password'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    
    if form.validate_on_submit():
        # Update user profile data
        current_user.full_name = form.full_name.data
        current_user.date_of_birth = form.date_of_birth.data
        current_user.gender = form.gender.data
        current_user.address = form.address.data
        current_user.state = form.state.data
        current_user.pincode = form.pincode.data
        current_user.annual_income = form.annual_income.data
        current_user.marital_status = form.marital_status.data
        current_user.notifications = form.notifications.data
        
        # Don't update email or mobile as they require verification
        
        # Save updates
        db.session.commit()
        flash(_('Profile updated successfully.'), 'success')
        return redirect(url_for('auth.profile'))
    
    change_password_form = ChangePasswordForm()
    
    return render_template('auth/profile.html', 
                          form=form, 
                          change_password_form=change_password_form,
                          title=_('My Profile'))

@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        if check_password_hash(current_user.password_hash, form.current_password.data):
            current_user.password_hash = generate_password_hash(form.new_password.data)
            db.session.commit()
            flash(_('Password changed successfully.'), 'success')
        else:
            flash(_('Current password is incorrect.'), 'danger')
    
    return redirect(url_for('auth.profile'))