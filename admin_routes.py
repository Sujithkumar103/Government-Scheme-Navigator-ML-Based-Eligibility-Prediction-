from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from app import db
from models import Admin, Scheme, EmailLog, Subscriber
from forms import AdminLoginForm, SchemeForm
from utils import notify_subscribers_about_new_scheme

# Create blueprint with static folder
admin_bp = Blueprint('admin', __name__, static_folder='static')

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    # If user is already logged in, redirect to dashboard
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
    
    form = AdminLoginForm()
    
    if form.validate_on_submit():
        # Find admin by username
        admin = Admin.query.filter_by(username=form.username.data).first()
        
        # Check if admin exists and password is correct
        if admin and check_password_hash(admin.password_hash, form.password.data):
            login_user(admin)
            flash('Login successful!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('admin/login.html', form=form)

@admin_bp.route('/logout')
@login_required
def logout():
    """Admin logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('admin.login'))

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard"""
    # Get all schemes
    schemes = Scheme.query.all()
    
    # Get subscription count
    subscriptions_count = Subscriber.query.filter_by(is_active=True).count()
    
    return render_template(
        'admin/dashboard.html', 
        schemes=schemes, 
        subscriptions_count=subscriptions_count
    )

@admin_bp.route('/add-scheme', methods=['GET', 'POST'])
@login_required
def add_scheme():
    """Add a new government scheme"""
    form = SchemeForm()
    
    if form.validate_on_submit():
        # Create a new scheme
        new_scheme = Scheme(
            name=form.name.data,
            scheme_type=form.scheme_type.data,
            description=form.description.data,
            department=form.department.data,
            website=form.website.data,
            eligibility_age_min=form.eligibility_age_min.data,
            eligibility_age_max=form.eligibility_age_max.data,
            eligibility_income_max=form.eligibility_income_max.data,
            eligibility_state=form.eligibility_state.data,
            eligibility_marital_status=form.eligibility_marital_status.data,
            benefits=form.benefits.data,
            documents_required=form.documents_required.data,
            steps_to_apply=form.steps_to_apply.data
        )
        
        db.session.add(new_scheme)
        db.session.commit()
        
        # Notify subscribers about the new scheme
        notify_count = notify_subscribers_about_new_scheme(new_scheme)
        
        flash(f'Scheme "{new_scheme.name}" added successfully! {notify_count} subscribers were notified.', 'success')
        return redirect(url_for('admin.dashboard'))
    
    return render_template('admin/add_scheme.html', form=form)

@admin_bp.route('/edit-scheme/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_scheme(id):
    """Edit an existing government scheme"""
    scheme = Scheme.query.get_or_404(id)
    form = SchemeForm(obj=scheme)
    
    if form.validate_on_submit():
        # Update scheme with form data
        scheme.name = form.name.data
        scheme.scheme_type = form.scheme_type.data
        scheme.description = form.description.data
        scheme.department = form.department.data
        scheme.website = form.website.data
        scheme.eligibility_age_min = form.eligibility_age_min.data
        scheme.eligibility_age_max = form.eligibility_age_max.data
        scheme.eligibility_income_max = form.eligibility_income_max.data
        scheme.eligibility_state = form.eligibility_state.data
        scheme.eligibility_marital_status = form.eligibility_marital_status.data
        scheme.benefits = form.benefits.data
        scheme.documents_required = form.documents_required.data
        scheme.steps_to_apply = form.steps_to_apply.data
        
        db.session.commit()
        
        flash(f'Scheme "{scheme.name}" updated successfully!', 'success')
        return redirect(url_for('admin.dashboard'))
    
    return render_template('admin/edit_scheme.html', form=form, scheme=scheme)

@admin_bp.route('/delete-scheme/<int:id>', methods=['POST'])
@login_required
def delete_scheme(id):
    """Delete a government scheme"""
    scheme = Scheme.query.get_or_404(id)
    
    db.session.delete(scheme)
    db.session.commit()
    
    flash(f'Scheme "{scheme.name}" deleted successfully!', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/email-logs')
@login_required
def email_logs():
    """View email notification logs"""
    # Get all email logs
    logs = EmailLog.query.order_by(EmailLog.timestamp.desc()).all()
    
    return render_template('admin/email_logs.html', emails=logs)
