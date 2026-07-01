"""
VibeWear AI - Utility Functions
===============================
Helper functions for authentication, validation, and file handling.
"""

import os
import re
import secrets
from functools import wraps
from flask import session, redirect, url_for, flash, request
from werkzeug.utils import secure_filename
from config import ALLOWED_EXTENSIONS, UPLOAD_FOLDER
from datetime import datetime


def log_upload_debug(message):
    """Log upload-related debug messages to a file."""
    log_file = os.path.join(UPLOAD_FOLDER, 'upload_debug.log')
    try:
        # Ensure directory exists before logging
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")
    except Exception:
        pass  # Fail silently if logging itself fails


def allowed_file(filename):
    """Check if file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, user_id):
    """
    Save an uploaded file with secure filename in a user-specific directory.
    
    Args:
        file: Flask file object
        user_id: User ID for organizing uploads
    
    Returns:
        str: Relative path to saved file (e.g., 'user_1/filename.jpg') or None if failed
    """
    if not file:
        log_upload_debug("FAILED: No file object received in save_uploaded_file")
        return None
        
    if not file.filename:
        log_upload_debug("FAILED: File object has empty filename")
        return None

    log_upload_debug(f"Attempting to save file: {file.filename} for user: {user_id}")

    try:
        if allowed_file(file.filename):
            # Create user-specific upload directory
            user_dir = f'user_{user_id}'
            user_upload_dir = os.path.join(UPLOAD_FOLDER, user_dir)
            
            if not os.path.exists(user_upload_dir):
                log_upload_debug(f"Creating directory: {user_upload_dir}")
                os.makedirs(user_upload_dir, exist_ok=True)
            
            # Generate secure filename with random prefix
            original_filename = secure_filename(file.filename)
            if not original_filename:
                # If secure_filename returns empty (e.g. only non-ascii), use a generic name
                original_filename = "uploaded_item"
                
            name, ext = os.path.splitext(original_filename)
            random_prefix = secrets.token_hex(8)
            unique_filename = f"{random_prefix}_{name}{ext}"
            
            filepath = os.path.join(user_upload_dir, unique_filename)
            log_upload_debug(f"Saving to path: {filepath}")
            
            file.save(filepath)
            
            if os.path.exists(filepath):
                log_upload_debug(f"SUCCESS: File saved at {filepath}")
                return f"{user_dir}/{unique_filename}"
            else:
                log_upload_debug(f"FAILED: File not found on disk after save operation at {filepath}")
        else:
            log_upload_debug(f"FAILED: Extension not allowed for file: {file.filename}")
    except Exception as e:
        import traceback
        error_msg = f"EXCEPTION in save_uploaded_file: {str(e)}\n{traceback.format_exc()}"
        log_upload_debug(error_msg)
        print(f"DEBUG: {error_msg}")
        
    return None


def delete_uploaded_file(image_url):
    """
    Delete an uploaded file.
    
    Args:
        image_url: Relative path stored in database (e.g., 'user_1/filename.jpg')
    """
    if image_url:
        filepath = os.path.join(UPLOAD_FOLDER, image_url.replace('/', os.sep))
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
                return True
            except Exception as e:
                print(f"DEBUG: delete_uploaded_file exception - {str(e)}")
    return False


def validate_email(email):
    """
    Validate email format.
    
    Args:
        email: Email string to validate
    
    Returns:
        bool: True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """
    Validate password strength.
    Requirements:
        - At least 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
    
    Args:
        password: Password string to validate
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    return True, "Password is valid"


def login_required(f):
    """
    Decorator to require login for a route.
    Redirects to login page if user is not authenticated.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user_id():
    """Get the current logged-in user's ID."""
    return session.get('user_id')


def is_logged_in():
    """Check if a user is currently logged in."""
    return 'user_id' in session


def generate_csrf_token():
    """Generate a CSRF token for forms."""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)
    return session['csrf_token']


def verify_csrf_token(token):
    """Verify a CSRF token."""
    return token == session.get('csrf_token')


def format_datetime(dt):
    """Format datetime object for display."""
    if dt:
        return dt.strftime('%B %d, %Y at %I:%M %p')
    return 'Never'


def format_date(dt):
    """Format date object for display."""
    if dt:
        return dt.strftime('%B %d, %Y')
    return 'Never'


def get_category_icon(category):
    """Get emoji icon for clothing category."""
    icons = {
        'tops': '👕',
        'bottoms': '👖',
        'outerwear': '🧥',
        'dresses': '👗',
        'footwear': '👟',
        'accessories': '👜'
    }
    return icons.get(category.lower(), '👔')


def get_color_hex(color_name):
    """Get hex color code for common color names."""
    color_map = {
        'black': '#000000',
        'white': '#FFFFFF',
        'red': '#FF0000',
        'blue': '#0000FF',
        'green': '#008000',
        'yellow': '#FFFF00',
        'purple': '#800080',
        'pink': '#FFC0CB',
        'orange': '#FFA500',
        'gray': '#808080',
        'grey': '#808080',
        'brown': '#8B4513',
        'navy': '#000080',
        'beige': '#F5F5DC',
        'cream': '#FFFDD0',
        'denim': '#1560BD',
        'olive': '#808000',
        'silver': '#C0C0C0',
        'gold': '#FFD700'
    }
    return color_map.get(color_name.lower(), '#CCCCCC')


def truncate_text(text, max_length=50):
    """Truncate text to specified length with ellipsis."""
    if text and len(text) > max_length:
        return text[:max_length - 3] + '...'
    return text


def generate_unique_id():
    """Generate a unique identifier."""
    return secrets.token_hex(16)


def safe_json_loads(json_str, default=None):
    """Safely load JSON string, return default on error."""
    import json
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default or {}


def paginate_query(query, page, per_page=12):
    """
    Paginate a SQLAlchemy query.
    
    Args:
        query: SQLAlchemy query object
        page: Current page number (1-indexed)
        per_page: Items per page
    
    Returns:
        Pagination object with items and metadata
    """
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'items': pagination.items,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev,
        'next_page': page + 1 if pagination.has_next else None,
        'prev_page': page - 1 if pagination.has_prev else None
    }


class FlashMessages:
    """Helper class for standardized flash messages."""
    
    @staticmethod
    def success(message):
        flash(message, 'success')
    
    @staticmethod
    def error(message):
        flash(message, 'danger')
    
    @staticmethod
    def warning(message):
        flash(message, 'warning')
    
    @staticmethod
    def info(message):
        flash(message, 'info')