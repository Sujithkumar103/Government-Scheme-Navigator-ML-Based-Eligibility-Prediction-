import os
import logging
from flask import Flask, request, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_login import LoginManager
from flask_babel import Babel
from flask_mail import Mail

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create base model class
class Base(DeclarativeBase):
    pass

# Initialize extensions
db = SQLAlchemy(model_class=Base)
login_manager = LoginManager()
babel = Babel()
mail = Mail()

def get_locale():
    # Get locale from URL parameter, user preference, or default to English
    if request.args.get('lang'):
        # Validate that the requested language is supported
        requested_lang = request.args.get('lang')
        from config import LANGUAGES
        if requested_lang in LANGUAGES:
            session['lang'] = requested_lang
    
    # Return the language from session or default to English
    return session.get('lang', 'en')

def create_app():
    # Create Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object('config.Config')
    
    # Set secret key from environment variable
    app.secret_key = os.environ.get("SESSION_SECRET", "dev_key_for_testing")
    
    # Configure proxy fix for proper URL generation behind proxies
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    babel.init_app(app, locale_selector=get_locale)
    mail.init_app(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Register blueprints
    from routes import routes_bp
    from admin_routes import admin_bp
    from auth import auth_bp
    app.register_blueprint(routes_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    # Create database tables
    with app.app_context():
        from models import Admin, Scheme, Subscriber, EmailLog, User, OTPVerification
        db.create_all()
        
        # Create default admin if none exists
        from werkzeug.security import generate_password_hash
        if not Admin.query.filter_by(username='admin').first():
            default_admin = Admin(
                username='admin',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(default_admin)
            db.session.commit()
            logging.info("Default admin user created")
    
    return app

# Create the app instance
app = create_app()
