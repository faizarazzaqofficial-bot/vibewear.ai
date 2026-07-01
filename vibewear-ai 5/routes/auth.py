"""
VibeWear AI - Authentication Routes
===================================
Handles user registration, login, logout, and profile management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from models import db, User
from utils import validate_email, validate_password, login_required, FlashMessages
from services import email_service

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    User Registration Route
    =======================
    Handles new user account creation with validation.
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not name:
            errors.append('Name is required')
        elif len(name) < 2:
            errors.append('Name must be at least 2 characters')
        
        if not email:
            errors.append('Email is required')
        elif not validate_email(email):
            errors.append('Please enter a valid email address')
        
        if not password:
            errors.append('Password is required')
        else:
            is_valid, msg = validate_password(password)
            if not is_valid:
                errors.append(msg)
        
        if password != confirm_password:
            errors.append('Passwords do not match')
        
        # Check for existing user
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            errors.append('An account with this email already exists')
        
        if errors:
            for error in errors:
                FlashMessages.error(error)
            return render_template('auth/register.html', 
                                   name=name, 
                                   email=email,
                                   errors=errors)
        
        # Create new user
        try:
            password_hash = generate_password_hash(password, method='pbkdf2:sha256')
            new_user = User(
                email=email,
                password_hash=password_hash,
                name=name
            )
            db.session.add(new_user)
            db.session.commit()
            
            FlashMessages.success('Account created successfully! Please log in.')
            return redirect(url_for('auth.login'))
        
        except Exception as e:
            db.session.rollback()
            FlashMessages.error('An error occurred. Please try again.')
            return render_template('auth/register.html', 
                                   name=name, 
                                   email=email)
    
    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    User Login Route
    ================
    Handles user authentication and session creation.
    """
    # Redirect if already logged in
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        # Validation
        if not email or not password:
            FlashMessages.error('Please enter both email and password')
            return render_template('auth/login.html', email=email)
        
        # Find user
        user = User.query.filter_by(email=email).first()
        
        if not user:
            FlashMessages.error('Invalid email or password')
            return render_template('auth/login.html', email=email)
        
        # Check password
        if not check_password_hash(user.password_hash, password):
            FlashMessages.error('Invalid email or password')
            return render_template('auth/login.html', email=email)
        
        # Check if account is active
        if not user.is_active:
            FlashMessages.error('Your account has been deactivated')
            return render_template('auth/login.html', email=email)
        
        # Create session
        session['user_id'] = user.id
        session['user_name'] = user.name
        session['user_email'] = user.email
        session.permanent = remember
        
        # Update last login
        from datetime import datetime
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        FlashMessages.success(f'Welcome back, {user.name}!')
        
        # Redirect to next page or dashboard
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect(url_for('main.dashboard'))
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    """
    User Logout Route
    =================
    Clears user session and redirects to login.
    """
    session.clear()
    FlashMessages.info('You have been logged out')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """
    User Profile Route
    ==================
    Allows users to view and update their profile.
    """
    user_id = session['user_id']
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            name = request.form.get('name', '').strip()
            
            if not name:
                FlashMessages.error('Name is required')
            else:
                user.name = name
                session['user_name'] = name
                db.session.commit()
                FlashMessages.success('Profile updated successfully')
        
        elif action == 'update_preferences':
            # Update style preferences
            preferences = {
                'preferred_colors': request.form.getlist('preferred_colors'),
                'preferred_styles': request.form.getlist('preferred_styles'),
                'size_preference': request.form.get('size_preference')
            }
            user.set_style_preferences(preferences)
            db.session.commit()
            FlashMessages.success('Style preferences updated')
        
        elif action == 'change_password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_new_password', '')
            
            # Verify current password
            if not check_password_hash(user.password_hash, current_password):
                FlashMessages.error('Current password is incorrect')
            elif new_password != confirm_password:
                FlashMessages.error('New passwords do not match')
            else:
                is_valid, msg = validate_password(new_password)
                if not is_valid:
                    FlashMessages.error(msg)
                else:
                    user.password_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
                    db.session.commit()
                    FlashMessages.success('Password changed successfully')
        
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/profile.html', user=user)


@auth_bp.route('/delete-account', methods=['POST'])
@login_required
def delete_account():
    """
    Delete Account Route
    ====================
    Permanently deletes user account and all associated data.
    """
    user_id = session['user_id']
    user = User.query.get_or_404(user_id)
    
    password = request.form.get('password', '')
    
    # Verify password
    if not check_password_hash(user.password_hash, password):
        FlashMessages.error('Incorrect password. Account deletion cancelled.')
        return redirect(url_for('auth.profile'))
    
    try:
        # Delete user (cascade will handle related data)
        db.session.delete(user)
        db.session.commit()
        
        # Clear session
        session.clear()
        
        FlashMessages.info('Your account has been permanently deleted')
        return redirect(url_for('main.index'))
    
    except Exception as e:
        db.session.rollback()
        FlashMessages.error('An error occurred. Please try again.')
        return redirect(url_for('auth.profile'))


def get_reset_token(user, expires_sec=3600):
    """Generate a secure token for password reset."""
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return s.dumps({'user_id': user.id}, salt='password-reset-salt')

def verify_reset_token(token, expires_sec=3600):
    """Verify the reset token and return the user."""
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        data = s.loads(token, salt='password-reset-salt', max_age=expires_sec)
    except (SignatureExpired, BadSignature):
        return None
    return User.query.get(data['user_id'])


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """
    Forgot Password Route
    =====================
    Sends a password reset email if the user exists.
    """
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        
        user = User.query.filter_by(email=email).first()
        if user:
            token = get_reset_token(user)
            reset_link = url_for('auth.reset_password', token=token, _external=True)
            
            # Send email
            if email_service.send_password_reset_email(user.email, reset_link):
                FlashMessages.info('Password reset instructions have been sent to your email.')
            else:
                FlashMessages.error('Failed to send email. Please ensure SMTP is configured correctly or try again later.')
        else:
            # We still show a generic message to prevent email enumeration
            FlashMessages.info('If an account exists with this email, you will receive password reset instructions.')
            
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html')


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """
    Reset Password Route
    ====================
    Verifies the token and allows the user to set a new password.
    """
    # Verify token
    user = verify_reset_token(token)
    if not user:
        FlashMessages.error('That is an invalid or expired token.')
        return redirect(url_for('auth.forgot_password'))
        
    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        errors = []
        if not password:
            errors.append('Password is required')
        else:
            is_valid, msg = validate_password(password)
            if not is_valid:
                errors.append(msg)
                
        if password != confirm_password:
            errors.append('Passwords do not match')
            
        if errors:
            for error in errors:
                FlashMessages.error(error)
            return render_template('auth/reset_password.html', token=token)
            
        # Update password
        try:
            user.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
            db.session.commit()
            FlashMessages.success('Your password has been updated! You are now able to log in.')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            FlashMessages.error('An error occurred. Please try again.')
            
    return render_template('auth/reset_password.html', token=token)