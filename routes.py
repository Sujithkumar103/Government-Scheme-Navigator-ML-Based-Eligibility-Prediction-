from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_babel import gettext as _
from models import Scheme
from forms import UserDetailsForm
from utils import find_eligible_schemes, save_subscriber

# Create blueprint with static folder
routes_bp = Blueprint('routes', __name__, static_folder='static')

@routes_bp.route('/')
def index():
    """Home page with scheme type selection"""
    scheme_types = [
        {'id': 'General', 'name': _('General Schemes'), 'icon': 'fa-file-alt', 'color': 'primary'},
        {'id': 'Female', 'name': _('Female Welfare'), 'icon': 'fa-female', 'color': 'danger'},
        {'id': 'Agriculture', 'name': _('Agriculture & Farming'), 'icon': 'fa-tractor', 'color': 'success'},
        {'id': 'Education', 'name': _('Education & Scholarship'), 'icon': 'fa-graduation-cap', 'color': 'info'},
        {'id': 'Healthcare', 'name': _('Healthcare & Medical'), 'icon': 'fa-heartbeat', 'color': 'warning'},
        {'id': 'Housing', 'name': _('Housing & Shelter'), 'icon': 'fa-home', 'color': 'secondary'},
        {'id': 'Business', 'name': _('Business & Startups'), 'icon': 'fa-briefcase', 'color': 'dark'},
        {'id': 'Employment', 'name': _('Employment & Skill'), 'icon': 'fa-tools', 'color': 'primary'},
        {'id': 'Pension', 'name': _('Pension & Retirement'), 'icon': 'fa-user-shield', 'color': 'danger'},
        {'id': 'Disability', 'name': _('Disability Welfare'), 'icon': 'fa-wheelchair', 'color': 'success'}
    ]
    
    return render_template('index.html', scheme_types=scheme_types)

@routes_bp.route('/user-form/<scheme_type>')
def user_form(scheme_type):
    """Display form for users to enter their details"""
    # Get display name for scheme type
    scheme_type_display = scheme_type
    for st in ['General', 'Female', 'Agriculture', 'Education', 'Healthcare', 'Housing', 'Business', 'Employment', 'Pension', 'Disability']:
        if st == scheme_type:
            scheme_type_display = st
            break
    
    form = UserDetailsForm()
    return render_template(
        'user_form.html', 
        form=form, 
        scheme_type=scheme_type, 
        scheme_type_display=scheme_type_display
    )

@routes_bp.route('/submit', methods=['POST'])
def submit():
    """Process user form submission and find eligible schemes"""
    if request.method == 'POST':
        # Get form data
        user_data = {
            'name': request.form.get('name'),
            'state': request.form.get('state'),
            'dob': request.form.get('dob'),
            'age': int(request.form.get('age')),
            'salary': float(request.form.get('salary')),
            'marital_status': request.form.get('marital_status'),
            'mobile': request.form.get('mobile'),
            'email': request.form.get('email'),
            'scheme_type': request.form.get('scheme_type'),
            'subscribe': 'subscribe' in request.form
        }
        
        # Find eligible schemes
        eligible_schemes = find_eligible_schemes(user_data)
        
        # Save subscriber if user opted in
        if 'subscribe' in request.form:
            save_subscriber(user_data)
            flash(_('You have successfully subscribed to notifications about new schemes.'), 'success')
        
        # Save user data in session for later use
        session['user_data'] = user_data
        
        # Redirect to schemes list
        return redirect(url_for('routes.schemes_list'))
    
    # If not POST, redirect to home
    return redirect(url_for('routes.index'))

@routes_bp.route('/schemes')
def schemes_list():
    """Display list of eligible schemes based on user data"""
    # Get user data from session
    user_data = session.get('user_data', None)
    
    if not user_data:
        flash(_('Please enter your details first.'), 'warning')
        return redirect(url_for('routes.index'))
    
    # Find eligible schemes
    eligible_schemes = find_eligible_schemes(user_data)
    
    return render_template('schemes_list.html', schemes=eligible_schemes, user_data=user_data)

@routes_bp.route('/scheme/<int:scheme_id>')
def scheme_details(scheme_id):
    """Display detailed information about a specific scheme"""
    scheme = Scheme.query.get_or_404(scheme_id)
    
    # Parse line-separated data
    benefits = scheme.benefits.split('\n') if scheme.benefits else []
    documents_required = scheme.documents_required.split('\n') if scheme.documents_required else []
    steps_to_apply = scheme.steps_to_apply.split('\n') if scheme.steps_to_apply else []
    
    return render_template(
        'scheme_details.html', 
        scheme=scheme,
        benefits=benefits,
        documents_required=documents_required,
        steps_to_apply=steps_to_apply
    )

@routes_bp.route('/offices')
def office_locator():
    """Display government office locator map"""
    state = request.args.get('state', '')
    
    # Get all states
    states = [
        'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 
        'Chhattisgarh', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 
        'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 
        'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab', 
        'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 
        'Uttar Pradesh', 'Uttarakhand', 'West Bengal', 
        'Andaman and Nicobar Islands', 'Chandigarh', 
        'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 
        'Jammu and Kashmir', 'Ladakh', 'Lakshadweep', 'Puducherry'
    ]
    
    return render_template('office_locator.html', states=states, selected_state=state)

@routes_bp.route('/change-language')
def change_language():
    """Change the language of the application"""
    lang = request.args.get('lang', 'en')
    session['lang'] = lang
    return redirect(request.referrer or url_for('routes.index'))

@routes_bp.route('/admin-login')
def admin_login():
    """Redirect to admin login"""
    return redirect(url_for('admin.login'))

@routes_bp.route('/service-worker.js')
def service_worker():
    """Serve the service worker JavaScript file"""
    return routes_bp.send_static_file('js/service-worker.js'), {'Content-Type': 'application/javascript'}

@routes_bp.route('/offline.html')
def offline():
    """Display offline page"""
    return render_template('offline.html')

@routes_bp.route('/manifest.json')
def manifest():
    """Serve the manifest.json file"""
    return routes_bp.send_static_file('manifest.json'), {'Content-Type': 'application/json'}
