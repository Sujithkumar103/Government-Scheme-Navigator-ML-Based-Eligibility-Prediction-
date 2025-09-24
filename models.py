from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey
from itsdangerous import URLSafeTimedSerializer
from config import Config

@login_manager.user_loader
def load_user(user_id):
    # Try to load regular user first, then admin if user not found
    user = User.query.get(int(user_id))
    if user:
        return user
    return Admin.query.get(int(user_id))

class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    mobile = Column(String(15), nullable=False)
    password_hash = Column(String(256), nullable=False)
    
    # Profile information
    full_name = Column(String(100), nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    gender = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(10), nullable=True)
    annual_income = Column(Float, nullable=True)
    marital_status = Column(String(50), nullable=True)
    
    # Verification status
    email_verified = Column(Boolean, default=False)
    mobile_verified = Column(Boolean, default=False)
    aadhar_verified = Column(Boolean, default=False)
    aadhar_number = Column(String(12), nullable=True)
    
    # Preferences
    notifications = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def get_reset_password_token(self):
        """Generate a token for password reset"""
        serializer = URLSafeTimedSerializer(Config.SECRET_KEY)
        return serializer.dumps({'reset_id': self.id}, salt='reset-password-salt')
    
    @staticmethod
    def verify_reset_password_token(token, max_age=3600):
        """Verify password reset token"""
        serializer = URLSafeTimedSerializer(Config.SECRET_KEY)
        try:
            data = serializer.loads(token, salt='reset-password-salt', max_age=max_age)
            return User.query.get(data['reset_id'])
        except:
            return None
    
    def get_email_verification_token(self):
        """Generate a token for email verification"""
        serializer = URLSafeTimedSerializer(Config.SECRET_KEY)
        return serializer.dumps({'email_verify_id': self.id}, salt='email-verification-salt')
    
    @staticmethod
    def verify_email_token(token, max_age=86400):  # 24 hours expiry
        """Verify email token"""
        serializer = URLSafeTimedSerializer(Config.SECRET_KEY)
        try:
            data = serializer.loads(token, salt='email-verification-salt', max_age=max_age)
            return User.query.get(data['email_verify_id'])
        except:
            return None

class Admin(UserMixin, db.Model):
    """Admin user model for authentication"""
    __tablename__ = 'admins'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    
    def __repr__(self):
        return f'<Admin {self.username}>'

class Scheme(db.Model):
    """Government scheme model"""
    __tablename__ = 'schemes'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    scheme_type = Column(String(50), nullable=False)  # General, Female, Agriculture, etc.
    description = Column(Text, nullable=False)
    department = Column(String(200), nullable=False)
    website = Column(String(200), nullable=False)
    
    # Eligibility criteria
    eligibility_age_min = Column(Integer, default=0)
    eligibility_age_max = Column(Integer, default=100)
    eligibility_income_max = Column(Float, default=0)  # 0 means no income limit
    eligibility_state = Column(String(100), default='All')  # 'All' means all states
    eligibility_marital_status = Column(String(50), default='Any')  # 'Any', 'Single', 'Married', etc.
    
    # Additional details
    benefits = Column(Text, nullable=True)  # Line-separated list of benefits
    documents_required = Column(Text, nullable=True)  # Line-separated list of documents
    steps_to_apply = Column(Text, nullable=True)  # Line-separated steps to apply
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Scheme {self.name}>'
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'scheme_type': self.scheme_type,
            'description': self.description,
            'department': self.department,
            'website': self.website,
            'eligibility_age_min': self.eligibility_age_min,
            'eligibility_age_max': self.eligibility_age_max,
            'eligibility_income_max': self.eligibility_income_max,
            'eligibility_state': self.eligibility_state,
            'eligibility_marital_status': self.eligibility_marital_status,
            'benefits': self.benefits.split('\n') if self.benefits else [],
            'documents_required': self.documents_required.split('\n') if self.documents_required else [],
            'steps_to_apply': self.steps_to_apply.split('\n') if self.steps_to_apply else [],
        }

class Subscriber(db.Model):
    """User subscription model for email notifications"""
    __tablename__ = 'subscribers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    mobile = Column(String(15), nullable=False)
    state = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    salary = Column(Float, nullable=False)
    marital_status = Column(String(50), nullable=False)
    dob = Column(DateTime, nullable=False)
    
    # Subscription details
    subscribed_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f'<Subscriber {self.email}>'

class OTPVerification(db.Model):
    """OTP for mobile verification"""
    __tablename__ = 'otp_verifications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    mobile = Column(String(15), nullable=False)
    otp = Column(String(6), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False)
    
    def __repr__(self):
        return f'<OTPVerification {self.mobile}>'
        
    @property
    def is_expired(self):
        """Check if OTP is expired"""
        return datetime.utcnow() > self.expires_at

class EmailLog(db.Model):
    """Log of emails sent to subscribers"""
    __tablename__ = 'email_logs'
    
    id = Column(Integer, primary_key=True)
    from_email = Column(String(100), nullable=False)
    to_email = Column(String(100), nullable=False)
    subject = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    content_type = Column(String(50), default='text/html')
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<EmailLog {self.to_email} - {self.subject}>'
