"""
VibeWear AI - Routes Module
===========================
Flask Blueprint routes for the application.
"""

from .auth import auth_bp
from .main import main_bp
from .wardrobe import wardrobe_bp
from .outfit import outfit_bp
from .shop import shop_bp
from .admin import admin_bp

# Export blueprints
__all__ = [
    'auth_bp',
    'main_bp',
    'wardrobe_bp',
    'outfit_bp',
    'shop_bp',
    'admin_bp'
]