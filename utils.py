from datetime import datetime, timedelta
from app import db, mail
from flask_mail import Message
from models import Scheme, Subscriber, EmailLog, User, OTPVerification
from flask import render_template, url_for, current_app
from werkzeug.security import generate_password_hash, check_password_hash
import logging
import random
import string
from twilio.rest import Client

def find_eligible_schemes(user_data):
    """Find schemes that the user is eligible for based on their profile data"""
    age = user_data.get('age', 0)
    income = user_data.get('salary', 0)
    state = user_data.get('state', '')
    marital_status = user_data.get('marital_status', '')
    scheme_type = user_data.get('scheme_type', '')
    
    # Base query
    query = Scheme.query
    
    # Filter by scheme type if specified
    if scheme_type and scheme_type != 'General':
        query = query.filter_by(scheme_type=scheme_type)
    
    # Filter by age eligibility
    query = query.filter(
        (Scheme.eligibility_age_min <= age) & 
        (Scheme.eligibility_age_max >= age)
    )
    
    # Filter by income eligibility - if eligibility_income_max is 0, it means no income limit
    query = query.filter(
        (Scheme.eligibility_income_max >= income) | 
        (Scheme.eligibility_income_max == 0)
    )
    
    # Filter by state eligibility - if eligibility_state is 'All', it means all states
    query = query.filter(
        (Scheme.eligibility_state == state) | 
        (Scheme.eligibility_state == 'All')
    )
    
    # Filter by marital status eligibility - if eligibility_marital_status is 'Any', it means any marital status
    query = query.filter(
        (Scheme.eligibility_marital_status == marital_status) | 
        (Scheme.eligibility_marital_status == 'Any')
    )
    
    return query.all()

def save_subscriber(user_data):
    """Save user as a subscriber if they opted in"""
    if user_data.get('subscribe'):
        # Check if subscriber already exists
        existing_subscriber = Subscriber.query.filter_by(email=user_data.get('email')).first()
        
        if existing_subscriber:
            # Update existing subscriber
            existing_subscriber.name = user_data.get('name')
            existing_subscriber.mobile = user_data.get('mobile')
            existing_subscriber.state = user_data.get('state')
            existing_subscriber.age = user_data.get('age')
            existing_subscriber.salary = user_data.get('salary')
            existing_subscriber.marital_status = user_data.get('marital_status')
            existing_subscriber.dob = datetime.strptime(user_data.get('dob'), '%Y-%m-%d')
            existing_subscriber.education = user_data.get('age')
            existing_subscriber.caste = user_data.get('caste')
            existing_subscriber.is_active = True
            
            db.session.commit()
            return existing_subscriber
        else:
            # Create new subscriber
            new_subscriber = Subscriber(
                name=user_data.get('name'),
                email=user_data.get('email'),
                mobile=user_data.get('mobile'),
                state=user_data.get('state'),
                age=user_data.get('age'),
                salary=user_data.get('salary'),
                marital_status=user_data.get('marital_status'),
                dob=datetime.strptime(user_data.get('dob'), '%Y-%m-%d')
            )
            
            db.session.add(new_subscriber)
            db.session.commit()
            
            # Send confirmation email
            send_subscription_confirmation(new_subscriber)
            
            return new_subscriber
    
    return None

def send_subscription_confirmation(subscriber):
    """Send a confirmation email to a new subscriber"""
    try:
        subject = "Subscription Confirmation - Indian Government Schemes Finder"
        
        # Render email template
        html_content = render_template(
            'emails/subscription_confirmation.html',
            name=subscriber.name
        )
        
        # Create message
        msg = Message(
            subject=subject,
            recipients=[subscriber.email],
            html=html_content
        )
        
        # Send email
        mail.send(msg)
        
        # Log the email
        log_email(
            from_email=msg.sender,
            to_email=subscriber.email,
            subject=subject,
            content=html_content
        )
        
        return True
    except Exception as e:
        logging.error(f"Failed to send subscription confirmation: {str(e)}")
        return False

def notify_subscribers_about_new_scheme(scheme):
    """Notify subscribers about a new scheme they may be eligible for"""
    # Find subscribers who might be eligible for this scheme
    subscribers = Subscriber.query.filter(
        (Subscriber.age >= scheme.eligibility_age_min) &
        (Subscriber.age <= scheme.eligibility_age_max) &
        ((Subscriber.salary <= scheme.eligibility_income_max) | (scheme.eligibility_income_max == 0)) &
        ((Subscriber.state == scheme.eligibility_state) | (scheme.eligibility_state == 'All')) &
        ((Subscriber.marital_status == scheme.eligibility_marital_status) | (scheme.eligibility_marital_status == 'Any')) &
        (Subscriber.is_active == True)
    ).all()
    
    # Send notification to each eligible subscriber
    for subscriber in subscribers:
        try:
            subject = f"New Eligible Scheme: {scheme.name}"
            
            # Render email template
            html_content = render_template(
                'emails/new_scheme_notification.html',
                name=subscriber.name,
                scheme=scheme
            )
            
            # Create message
            msg = Message(
                subject=subject,
                recipients=[subscriber.email],
                html=html_content
            )
            
            # Send email
            mail.send(msg)
            
            # Log the email
            log_email(
                from_email=msg.sender,
                to_email=subscriber.email,
                subject=subject,
                content=html_content
            )
        except Exception as e:
            logging.error(f"Failed to send notification to {subscriber.email}: {str(e)}")
    
    return len(subscribers)

def log_email(from_email, to_email, subject, content, content_type='text/html'):
    """Log an email in the database"""
    try:
        email_log = EmailLog(
            from_email=from_email,
            to_email=to_email,
            subject=subject,
            content=content,
            content_type=content_type
        )
        
        db.session.add(email_log)
        db.session.commit()
        
        return True
    except Exception as e:
        logging.error(f"Failed to log email: {str(e)}")
        return False

# Authentication related utility functions

def hash_password(password):
    """Generate password hash"""
    return generate_password_hash(password)

def check_password(user, password):
    """Check if password matches for the user"""
    return check_password_hash(user.password_hash, password)

def send_verification_email(user):
    """Send email verification link to user"""
    try:
        # Generate verification token
        token = user.get_email_verification_token()
        
        # Create verification URL
        verify_url = url_for('auth.verify_email', token=token, _external=True)
        
        # Email subject and content
        subject = "Verify Your Email Address - Indian Government Schemes Finder"
        
        html_content = render_template(
            'emails/verify_email.html',
            username=user.username,
            verify_url=verify_url
        )
        
        # Create message
        msg = Message(
            subject=subject,
            recipients=[user.email],
            html=html_content
        )
        
        # Send email
        mail.send(msg)
        
        # Log the email
        log_email(
            from_email=msg.sender,
            to_email=user.email,
            subject=subject,
            content=html_content
        )
        
        return True
    except Exception as e:
        logging.error(f"Failed to send verification email: {str(e)}")
        return False

def send_password_reset_email(user):
    """Send password reset link to user"""
    try:
        # Generate reset token
        token = user.get_reset_password_token()
        
        # Create reset URL
        reset_url = url_for('auth.reset_password', token=token, _external=True)
        
        # Email subject and content
        subject = "Password Reset Request - Indian Government Schemes Finder"
        
        html_content = render_template(
            'emails/reset_password.html',
            username=user.username,
            reset_url=reset_url
        )
        
        # Create message
        msg = Message(
            subject=subject,
            recipients=[user.email],
            html=html_content
        )
        
        # Send email
        mail.send(msg)
        
        # Log the email
        log_email(
            from_email=msg.sender,
            to_email=user.email,
            subject=subject,
            content=html_content
        )
        
        return True
    except Exception as e:
        logging.error(f"Failed to send password reset email: {str(e)}")
        return False

def generate_otp(length=6):
    """Generate a random OTP of specified length"""
    return ''.join(random.choices(string.digits, k=length))

def send_mobile_verification(user):
    """Send OTP to user's mobile phone using Twilio (alias for send_mobile_verification_otp)"""
    return send_mobile_verification_otp(user)

def send_mobile_verification_otp(user):
    """Send OTP to user's mobile phone using Twilio"""
    try:
        # Delete any existing OTP records for this user
        OTPVerification.query.filter_by(user_id=user.id, is_used=False).delete()
        db.session.commit()
        
        # Generate new OTP
        otp = generate_otp()
        
        # Set expiry time (10 minutes)
        expiry = datetime.utcnow() + timedelta(seconds=current_app.config['OTP_EXPIRY'])
        
        # Create OTP record
        otp_record = OTPVerification(
            user_id=user.id,
            mobile=user.mobile,
            otp=otp,
            expires_at=expiry
        )
        
        db.session.add(otp_record)
        db.session.commit()
        
        # Send OTP via SMS using Twilio
        account_sid = current_app.config['TWILIO_ACCOUNT_SID']
        auth_token = current_app.config['TWILIO_AUTH_TOKEN']
        from_phone = current_app.config['TWILIO_PHONE_NUMBER']
        
        if account_sid and auth_token and from_phone:
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body=f"Your OTP for mobile verification on Indian Government Schemes Finder is: {otp}. Valid for 10 minutes.",
                from_=from_phone,
                to=f"+91{user.mobile}"  # Assuming Indian mobile numbers with country code
            )
            
            logging.info(f"OTP sent to {user.mobile}, Twilio SID: {message.sid}")
            return True
        else:
            logging.error("Twilio credentials not configured properly")
            return False
    except Exception as e:
        logging.error(f"Failed to send mobile verification OTP: {str(e)}")
        return False

def verify_mobile_otp(user, otp_input):
    """Verify OTP entered by user"""
    try:
        # Find the latest unused OTP for this user
        otp_record = OTPVerification.query.filter_by(
            user_id=user.id,
            is_used=False
        ).order_by(OTPVerification.created_at.desc()).first()
        
        if not otp_record:
            return False, "No OTP found or OTP has expired. Please request a new one."
        
        if otp_record.is_expired:
            return False, "OTP has expired. Please request a new one."
        
        if otp_record.otp != otp_input:
            return False, "Invalid OTP. Please try again."
        
        # Mark OTP as used
        otp_record.is_used = True
        
        # Mark user's mobile as verified
        user.mobile_verified = True
        
        db.session.commit()
        return True, "Mobile number verified successfully."
    except Exception as e:
        logging.error(f"Error verifying OTP: {str(e)}")
        return False, "An error occurred. Please try again."

def verify_aadhar(user, aadhar_number):
    """Verify Aadhar number (simplified version for demonstration)"""
    try:
        # In a real application, this would integrate with the Aadhar verification API
        # For demonstration, we'll just check if the number is 12 digits and validate with a simple algorithm
        
        if not aadhar_number or len(aadhar_number) != 12 or not aadhar_number.isdigit():
            return False, "Invalid Aadhar number format. Must be 12 digits."
        
        # Simple validation (this is NOT how real Aadhar validation works)
        # In a real app, you would integrate with the official Aadhar API
        # This is just a placeholder demonstration
        
        # Update user details
        user.aadhar_number = aadhar_number
        user.aadhar_verified = True
        db.session.commit()
        
        return True, "Aadhar number verified successfully."
    except Exception as e:
        logging.error(f"Error verifying Aadhar number: {str(e)}")
        return False, "An error occurred. Please try again."
