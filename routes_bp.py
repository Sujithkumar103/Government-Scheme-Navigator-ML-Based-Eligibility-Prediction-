import os
import csv
import logging
from datetime import datetime
from functools import wraps
from flask import Blueprint, render_template, flash, redirect, url_for, request, session, jsonify, g, current_app, send_file
from flask_babel import _, get_locale
from flask_mail import Message
from flask_login import login_required, current_user
from werkzeug.security import check_password_hash
from app import db
from models import User, Scheme, Subscription
from forms import AdminLoginForm, SchemeForm
from config import LANGUAGES

# Create blueprint
routes_bp = Blueprint('routes', __name__)

# Configure logger
logger = logging.getLogger(__name__)

def update_schemes_csv():
    """
    Update the schemes.csv file with all schemes from the database.
    This ensures the CSV file stays in sync with the database.
    """
    try:
        csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schemes.csv')
        
        # Get all schemes from database
        schemes = Scheme.query.all()
        
        # Define CSV headers based on the scheme model
        fieldnames = [
            'name', 'description', 'eligibility_age_min', 'eligibility_age_max', 
            'eligibility_income_max', 'eligibility_state', 'eligibility_marital_status', 
            'website', 'department', 'scheme_type'
        ]
        
        # Write to CSV file
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for scheme in schemes:
                writer.writerow({
                    'name': scheme.name,
                    'description': scheme.description,
                    'eligibility_age_min': scheme.eligibility_age_min,
                    'eligibility_age_max': scheme.eligibility_age_max,
                    'eligibility_income_max': scheme.eligibility_income_max,
                    'eligibility_state': scheme.eligibility_state,
                    'eligibility_marital_status': scheme.eligibility_marital_status,
                    'website': scheme.website,
                    'department': scheme.department,
                    'scheme_type': scheme.scheme_type
                })
        
        logger.info(f"Successfully updated schemes.csv with {len(schemes)} schemes")
        return True
    except Exception as e:
        logger.error(f"Error updating schemes.csv: {e}")
        return False

def calculate_age(dob_str):
    """Calculate age from date of birth string"""
    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d")
        today = datetime.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    except Exception as e:
        logger.error(f"Error calculating age: {e}")
        return 0

def admin_required(f):
    """Decorator for routes that require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session or not session['admin_logged_in']:
            flash(_('You need to be logged in as admin to access this page'), 'danger')
            return redirect(url_for('routes.admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@routes_bp.before_app_request
def before_request():
    g.locale = str(get_locale())
    g.languages = LANGUAGES

@routes_bp.context_processor
def inject_languages():
    return dict(languages=LANGUAGES)

@routes_bp.route('/')
def index():
    # Show the scheme types selection page
    return render_template('scheme_types.html')

@routes_bp.route('/offline.html')
def offline():
    # Offline page for PWA
    return render_template('offline.html')

@routes_bp.route('/service-worker.js')
def service_worker():
    # Serve service worker with correct MIME type
    response = current_app.send_static_file('js/service-worker.js')
    response.headers['Content-Type'] = 'application/javascript'
    return response

@routes_bp.route('/set_language/<language>')
def set_language(language):
    # Set user's preferred language
    if language in LANGUAGES:
        session['language'] = language
        flash(_('Language changed successfully'), 'success')
    else:
        flash(_('Language not supported'), 'danger')
    
    # Redirect back to referring page or home
    return redirect(request.referrer or url_for('routes.index'))

@routes_bp.route('/user_form')
def user_form():
    # Get scheme type from query parameter
    scheme_type = request.args.get('scheme_type', 'All')
    
    # Map scheme type to display name for the template
    scheme_type_display = scheme_type
    
    return render_template('user_form.html', scheme_type=scheme_type, scheme_type_display=scheme_type_display)

@routes_bp.route('/submit', methods=['POST'])
def submit():
    # Process form submission
    if request.method == 'POST':
        # Extract form data
        user_data = {
            'name': request.form.get('name'),
            'state': request.form.get('state'),
            'dob': request.form.get('dob'),
            'age': int(request.form.get('age', 0)),
            'salary': float(request.form.get('salary', 0)),
            'marital_status': request.form.get('marital_status'),
            'mobile': request.form.get('mobile'),
            'email': request.form.get('email'),
            'subscribed': 'subscribe' in request.form,
        }
        
        # Get scheme type if provided
        scheme_type = request.form.get('scheme_type', 'All')
        
        # Find eligible schemes
        if scheme_type and scheme_type != 'All':
            schemes_query = Scheme.query.filter_by(scheme_type=scheme_type)
        else:
            schemes_query = Scheme.query.all()
        
        # Filter eligible schemes based on user data
        eligible_schemes = []
        for scheme in schemes_query:
            if scheme.is_eligible(user_data):
                eligible_schemes.append(scheme)
        
        # Create subscription if user opted in
        if user_data['subscribed']:
            try:
                # Check if user exists, if not create a new one
                user = User.query.filter_by(email=user_data['email']).first()
                if not user:
                    user = User(
                        username=user_data['email'].split('@')[0],
                        email=user_data['email'],
                        is_admin=False
                    )
                    user.set_password(os.urandom(12).hex())
                    db.session.add(user)
                    db.session.flush()
                
                # Create or update subscription
                subscription = Subscription.query.filter_by(email=user_data['email']).first()
                if not subscription:
                    subscription = Subscription(
                        user_id=user.id,
                        email=user_data['email'],
                        name=user_data['name'],
                        age=user_data['age'],
                        state=user_data['state'],
                        salary=user_data['salary'],
                        marital_status=user_data['marital_status'],
                        is_active=True
                    )
                    db.session.add(subscription)
                else:
                    subscription.is_active = True
                    subscription.name = user_data['name']
                    subscription.age = user_data['age']
                    subscription.state = user_data['state']
                    subscription.salary = user_data['salary']
                    subscription.marital_status = user_data['marital_status']
                
                db.session.commit()
                
                # Send confirmation email
                try:
                    from sendgrid_helper import send_email
                    
                    subject = _('Subscription Confirmation - Government Schemes Finder')
                    
                    # Plain text email
                    text_content = _('''Thank you for subscribing to Government Schemes Finder!
                    
We will notify you when new schemes matching your profile are added.

Your profile details:
- Name: %(name)s
- Age: %(age)s
- State: %(state)s
- Annual Income: ₹%(salary)s
- Marital Status: %(marital_status)s

You can unsubscribe at any time by clicking the unsubscribe link in our emails.

Regards,
Government Schemes Finder Team
''') % user_data

                    # HTML email
                    html_content = _('''
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <h2 style="color: #3e67b1;">Thank you for subscribing to Government Schemes Finder!</h2>
                        
                        <p>We will notify you when new schemes matching your profile are added.</p>
                        
                        <div style="background-color: #f5f5f5; padding: 15px; border-left: 4px solid #3e67b1; margin: 15px 0;">
                            <h3 style="color: #3e67b1; margin-top: 0;">Your Profile Details</h3>
                            <ul>
                                <li><strong>Name:</strong> %(name)s</li>
                                <li><strong>Age:</strong> %(age)s</li>
                                <li><strong>State:</strong> %(state)s</li>
                                <li><strong>Annual Income:</strong> ₹%(salary)s</li>
                                <li><strong>Marital Status:</strong> %(marital_status)s</li>
                            </ul>
                        </div>
                        
                        <p>You can unsubscribe at any time by clicking the unsubscribe link in our emails.</p>
                        
                        <p style="margin-top: 30px;">Regards,<br>Government Schemes Finder Team</p>
                    </div>
                    ''') % user_data
                    
                    # Send email using our helper (will log locally if no API key)
                    success = send_email(
                        to_email=user_data['email'],
                        subject=subject,
                        text_content=text_content,
                        html_content=html_content
                    )
                    
                    if success:
                        logger.info(f"Confirmation email sent to {user_data['email']}")
                    else:
                        logger.warning(f"Failed to send confirmation email to {user_data['email']}")
                        
                except Exception as e:
                    logger.error(f"Failed to send email: {e}")
                    # Don't show error to user, just log it
            
            except Exception as e:
                logger.error(f"Error saving subscription: {e}")
                flash(_('There was an error saving your subscription. Please try again later.'), 'danger')
        
        # Render results page with eligible schemes
        return render_template('results.html', 
                               schemes=eligible_schemes, 
                               user_data=user_data,
                               scheme_type=scheme_type)
    
    # If not POST method, redirect to index
    return redirect(url_for('routes.index'))

@routes_bp.route('/admin')
def admin_dashboard():
    # Redirect to login if not logged in
    if 'admin_logged_in' not in session or not session['admin_logged_in']:
        return redirect(url_for('routes.admin_login'))
    
    # Get all schemes
    schemes = Scheme.query.order_by(Scheme.updated_at.desc()).all()
    
    # Get subscription stats
    subscriptions_count = Subscription.query.filter_by(is_active=True).count()
    
    return render_template('admin/dashboard.html', 
                           schemes=schemes, 
                           subscriptions_count=subscriptions_count)

@routes_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    form = AdminLoginForm()
    
    if form.validate_on_submit():
        # Check credentials from config
        admin_username = current_app.config.get('ADMIN_USERNAME')
        admin_password = current_app.config.get('ADMIN_PASSWORD')
        
        if form.username.data == admin_username and form.password.data == admin_password:
            session['admin_logged_in'] = True
            flash(_('Login successful'), 'success')
            return redirect(url_for('routes.admin_dashboard'))
        else:
            flash(_('Invalid username or password'), 'danger')
    
    return render_template('admin/login.html', form=form)

@routes_bp.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash(_('You have been logged out'), 'success')
    return redirect(url_for('routes.admin_login'))

@routes_bp.route('/admin/add_scheme', methods=['GET', 'POST'])
@admin_required
def add_scheme():
    form = SchemeForm()
    
    if form.validate_on_submit():
        try:
            # Create the new scheme
            scheme = Scheme(
                name=form.name.data,
                description=form.description.data,
                scheme_type=form.scheme_type.data,
                department=form.department.data,
                website=form.website.data,
                eligibility_age_min=form.eligibility_age_min.data,
                eligibility_age_max=form.eligibility_age_max.data,
                eligibility_income_max=form.eligibility_income_max.data,
                eligibility_state=form.eligibility_state.data,
                eligibility_marital_status=form.eligibility_marital_status.data,
                benefits=form.benefits.data,
                documents_required=form.documents_required.data
            )
            
            # Add and commit to get the ID assigned
            db.session.add(scheme)
            db.session.commit()
            
            logger.info(f"New scheme added: {scheme.name} (ID: {scheme.id})")
            logger.info(f"Scheme eligibility: Age {scheme.eligibility_age_min}-{scheme.eligibility_age_max}, " +
                       f"Income max: ₹{scheme.eligibility_income_max}, " +
                       f"State: {scheme.eligibility_state}, " +
                       f"Marital Status: {scheme.eligibility_marital_status}")
            
            # Check if there are any active subscriptions before attempting to notify
            subscription_count = Subscription.query.filter_by(is_active=True).count()
            
            if subscription_count > 0:
                # Notify subscribers who may be eligible for this new scheme
                logger.info(f"Attempting to notify {subscription_count} eligible subscribers about new scheme")
                notification_count = notify_eligible_subscribers(scheme)
                
                logger.info(f"Notification process completed: {notification_count} subscribers notified")
                
                if notification_count > 0:
                    flash(_('Scheme added successfully. %(count)s eligible subscribers were notified.', count=notification_count), 'success')
                else:
                    flash(_('Scheme added successfully. No eligible subscribers were found for notification.'), 'success')
            else:
                logger.info("No active subscriptions found, skipping notification process")
                flash(_('Scheme added successfully. There are no active subscribers in the system.'), 'success')
                
            # Update schemes.csv file
            if update_schemes_csv():
                logger.info("schemes.csv file updated successfully")
            else:
                logger.warning("Failed to update schemes.csv file")
                
        except Exception as e:
            logger.error(f"Error adding scheme: {str(e)}")
            db.session.rollback()
            flash(_('An error occurred while adding the scheme. Please try again.'), 'danger')
            
        return redirect(url_for('routes.admin_dashboard'))
        
    return render_template('admin/add_scheme.html', form=form)

@routes_bp.route('/admin/edit_scheme/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_scheme(id):
    # Get the scheme from database
    scheme = Scheme.query.get_or_404(id)
    
    # Create form and populate with existing data
    form = SchemeForm(obj=scheme)
    
    if form.validate_on_submit():
        # Update scheme with form data
        form.populate_obj(scheme)
        
        try:
            # Update timestamp
            scheme.updated_at = datetime.utcnow()
            
            # Save to database
            db.session.commit()
            
            flash(_('Scheme updated successfully'), 'success')
            
            # Update schemes.csv file
            if update_schemes_csv():
                logger.info("schemes.csv file updated successfully after editing scheme")
            else:
                logger.warning("Failed to update schemes.csv file after editing scheme")
                
            return redirect(url_for('routes.admin_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(_('An error occurred while updating the scheme. Please try again.'), 'danger')
    
    return render_template('admin/edit_scheme.html', form=form, scheme=scheme)

@routes_bp.route('/admin/delete_scheme/<int:id>', methods=['POST'])
@admin_required
def delete_scheme(id):
    # Get the scheme
    scheme = Scheme.query.get_or_404(id)
    
    # Delete scheme
    db.session.delete(scheme)
    db.session.commit()
    
    flash(_('Scheme deleted successfully'), 'success')
    
    # Update schemes.csv file
    if update_schemes_csv():
        logger.info("schemes.csv file updated successfully after deleting scheme")
    else:
        logger.warning("Failed to update schemes.csv file after deleting scheme")
        
    return redirect(url_for('routes.admin_dashboard'))

@routes_bp.route('/admin/email_logs')
@admin_required
def email_logs():
    """View email notification logs"""
    emails = []
    
    try:
        # Get email logs from file
        log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'email_logs.txt')
        
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            # Parse JSON line
                            import json
                            email_data = json.loads(line)
                            emails.append(email_data)
                        except:
                            logger.error(f"Invalid JSON in email log: {line}")
        else:
            flash(_('No email logs found'), 'info')
            
    except Exception as e:
        logger.error(f"Error reading email logs: {e}")
        flash(_('Error reading email logs'), 'danger')
        
    return render_template('admin/email_logs.html', emails=emails)

@routes_bp.route('/gov-offices-map')
def government_offices_map():
    """Display a map of nearby government offices"""
    # This endpoint renders a map showing government offices
    # where citizens can get help with applying for schemes
    
    # For now, we're just displaying a static map with some predefined locations
    # In the future, this could be enhanced with a real map API and dynamic markers
    
    return render_template('government_offices_map.html')

@routes_bp.route('/scheme/<int:id>')
def scheme_details(id):
    """Display detailed information about a specific scheme"""
    # Get the scheme from database
    scheme = Scheme.query.get_or_404(id)
    
    return render_template('scheme_details.html', scheme=scheme)

def notify_eligible_subscribers(scheme):
    """
    Notify subscribers who may be eligible for a new scheme
    
    Parameters:
    scheme (Scheme): The new scheme that was added
    
    Returns:
    int: Number of subscribers notified
    """
    from sendgrid_helper import send_email
    
    # Get active subscriptions
    subscriptions = Subscription.query.filter_by(is_active=True).all()
    
    logger.info(f"Found {len(subscriptions)} active subscriptions")
    logger.info(f"Scheme criteria - Age range: {scheme.eligibility_age_min}-{scheme.eligibility_age_max}, " +
               f"Income max: ₹{scheme.eligibility_income_max}, " +
               f"State: {scheme.eligibility_state}, " +
               f"Marital Status: {scheme.eligibility_marital_status}")
    
    notification_count = 0
    
    for subscription in subscriptions:
        # Check eligibility based on subscriber profile
        subscriber_data = {
            'age': subscription.age,
            'salary': subscription.salary,
            'state': subscription.state,
            'marital_status': subscription.marital_status
        }
        
        logger.info(f"Checking eligibility for subscriber {subscription.id} ({subscription.name}): " +
                   f"Age: {subscription.age}, Salary: ₹{subscription.salary}, " +
                   f"State: {subscription.state}, Marital Status: {subscription.marital_status}")
        
        is_eligible = True
        
        # Check age criteria if specified
        if scheme.eligibility_age_min is not None and subscription.age < scheme.eligibility_age_min:
            is_eligible = False
        if scheme.eligibility_age_max is not None and subscription.age > scheme.eligibility_age_max:
            is_eligible = False
            
        # Check income criteria if specified
        if scheme.eligibility_income_max is not None and subscription.salary > scheme.eligibility_income_max:
            is_eligible = False
            
        # Check state criteria if specified
        if scheme.eligibility_state and scheme.eligibility_state != 'All' and subscription.state != scheme.eligibility_state:
            is_eligible = False
            
        # Check marital status criteria if specified
        if scheme.eligibility_marital_status and scheme.eligibility_marital_status != 'Any' and subscription.marital_status != scheme.eligibility_marital_status:
            is_eligible = False
            
        # If eligible, send notification
        if is_eligible:
            try:
                # Prepare email content
                subject = _('New Government Scheme Available - %(scheme_name)s', scheme_name=scheme.name)
                
                # Plain text email
                text_content = _('''Hello %(name)s,

Based on your profile, you may be eligible for a new government scheme:

%(scheme_name)s

Description: %(description)s

Benefits:
%(benefits)s

Required Documents:
%(documents)s

Steps to Apply:
%(steps)s

For more information, visit: %(website)s

Regards,
Government Schemes Finder Team
''') % {
    'name': subscription.name,
    'scheme_name': scheme.name,
    'description': scheme.description,
    'benefits': scheme.benefits or _('Not specified'),
    'documents': scheme.documents_required or _('Not specified'),
    'steps': scheme.steps_to_apply or _('Not specified'),
    'website': scheme.website or _('Not available')
}

                # HTML email
                html_content = _('''
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #3e67b1;">New Government Scheme Available</h2>
                    
                    <p>Hello %(name)s,</p>
                    
                    <p>Based on your profile, you may be eligible for a new government scheme:</p>
                    
                    <div style="background-color: #f5f5f5; padding: 15px; border-left: 4px solid #3e67b1; margin: 15px 0;">
                        <h3 style="color: #3e67b1; margin-top: 0;">%(scheme_name)s</h3>
                        <p><strong>Description:</strong> %(description)s</p>
                        
                        <h4 style="color: #3e67b1;">Benefits:</h4>
                        <p>%(benefits)s</p>
                        
                        <h4 style="color: #3e67b1;">Required Documents:</h4>
                        <p>%(documents)s</p>
                        
                        <h4 style="color: #3e67b1;">Steps to Apply:</h4>
                        <p>%(steps)s</p>
                        
                        <p><strong>For more information, visit:</strong> <a href="%(website)s">%(website)s</a></p>
                    </div>
                    
                    <p style="margin-top: 30px;">Regards,<br>Government Schemes Finder Team</p>
                </div>
                ''') % {
                    'name': subscription.name,
                    'scheme_name': scheme.name,
                    'description': scheme.description,
                    'benefits': scheme.benefits or _('Not specified'),
                    'documents': scheme.documents_required or _('Not specified'),
                    'steps': scheme.steps_to_apply or _('Not specified'),
                    'website': scheme.website or _('Not available')
                }
                
                # Send email
                success = send_email(
                    to_email=subscription.email,
                    subject=subject,
                    text_content=text_content,
                    html_content=html_content
                )
                
                if success:
                    notification_count += 1
                    logger.info(f"Notification for scheme {scheme.name} sent to {subscription.email}")
                else:
                    logger.warning(f"Failed to send notification to {subscription.email}")
                    
            except Exception as e:
                logger.error(f"Failed to send notification email: {e}")
                continue
    
    return notification_count