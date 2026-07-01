"""
VibeWear AI - Configuration File
================================
Central configuration for Flask application, database, and external APIs.
"""

import os
from datetime import timedelta

# Base directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Database configuration
DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "vibewear.db")}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Security configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'vibewear-ai-secret-key-2024-secure-fashion-app')
SESSION_TYPE = 'filesystem'
PERMANENT_SESSION_LIFETIME = timedelta(days=7)

# CSRF Protection
WTF_CSRF_ENABLED = True
WTF_CSRF_SECRET_KEY = os.environ.get('WTF_CSRF_SECRET_KEY', 'csrf-secret-key-vibewear')

# File upload configuration
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'images', 'uploads')
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'jfif', 'avif', 'heic', 'heif'}

# Weather API Configuration
# Get your free API key from: https://openweathermap.org/api
WEATHER_API_KEY = os.environ.get('OPENWEATHER_API_KEY', '2315e6468cd6f7dc04107846bb2d7f4d')
WEATHER_API_URL = 'https://api.openweathermap.org/data/2.5/weather'

# AI Recommendation Configuration
AI_CONFIG = {
    'min_items_for_outfit': 2,
    'max_outfit_suggestions': 5,
    'color_compatibility_threshold': 0.6,
    'weather_weight': 0.4,
    'occasion_weight': 0.3,
    'style_weight': 0.3
}

# Color compatibility matrix for AI recommendations
COLOR_COMPATIBILITY = {
    'black': ['white', 'gray', 'red', 'blue', 'pink', 'gold', 'silver'],
    'white': ['black', 'navy', 'blue', 'red', 'gray', 'beige', 'brown'],
    'navy': ['white', 'gray', 'beige', 'pink', 'light_blue', 'cream'],
    'gray': ['white', 'black', 'navy', 'red', 'pink', 'blue', 'yellow'],
    'beige': ['navy', 'brown', 'white', 'olive', 'cream'],
    'red': ['black', 'white', 'gray', 'navy', 'denim'],
    'blue': ['white', 'gray', 'beige', 'brown', 'navy'],
    'green': ['white', 'beige', 'brown', 'navy', 'cream'],
    'pink': ['gray', 'navy', 'white', 'denim', 'beige'],
    'yellow': ['navy', 'gray', 'white', 'denim', 'beige'],
    'purple': ['white', 'gray', 'black', 'silver'],
    'orange': ['navy', 'white', 'brown', 'beige'],
    'brown': ['beige', 'white', 'cream', 'navy', 'olive'],
    'denim': ['white', 'gray', 'black', 'red', 'pink', 'beige'],
    'olive': ['white', 'beige', 'brown', 'cream', 'navy'],
    'cream': ['navy', 'brown', 'olive', 'beige', 'denim']
}

# Clothing categories with types
CLOTHING_CATEGORIES = {
    'tops': ['t-shirt', 'shirt', 'blouse', 'sweater', 'hoodie', 'tank_top', 'crop_top', 'polo'],
    'bottoms': ['jeans', 'pants', 'shorts', 'skirt', 'trousers', 'leggings', 'cargo_pants'],
    'outerwear': ['jacket', 'coat', 'blazer', 'cardigan', 'vest', 'windbreaker'],
    'dresses': ['dress', 'gown', 'jumpsuit', 'romper'],
    'footwear': ['sneakers', 'boots', 'sandals', 'heels', 'flats', 'loafers', 'slippers'],
    'accessories': ['hat', 'scarf', 'belt', 'watch', 'jewelry', 'bag', 'sunglasses', 'gloves'],
    'activewear': ['sports_bra', 'gym_shorts', 'track_pants', 'workout_shirt', 'yoga_pants'],
    'sleepwear': ['pajamas', 'nightgown', 'robe', 'sleep_shirt'],
    'swimwear': ['swimsuit', 'bikini', 'swim_trunks', 'board_shorts', 'cover_up'],
    'suits': ['suit', 'tuxedo', 'tailored_suit']
}

# Occasion types for outfit generation
OCCASIONS = [
    'casual',
    'formal',
    'business',
    'party',
    'date',
    'workout',
    'travel',
    'outdoor'
]

# Weather-based clothing recommendations
WEATHER_RECOMMENDATIONS = {
    'hot': {
        'min_temp': 25,
        'preferred_categories': ['tops', 'bottoms', 'dresses', 'footwear', 'accessories'],
        'avoid_categories': ['outerwear'],
        'preferred_fabrics': ['cotton', 'linen', 'silk'],
        'colors': ['white', 'beige', 'light_blue', 'pastel']
    },
    'warm': {
        'min_temp': 18,
        'max_temp': 25,
        'preferred_categories': ['tops', 'bottoms', 'dresses', 'footwear', 'accessories'],
        'avoid_categories': ['heavy_outerwear'],
        'preferred_fabrics': ['cotton', 'linen'],
        'colors': ['all']
    },
    'mild': {
        'min_temp': 10,
        'max_temp': 18,
        'preferred_categories': ['tops', 'bottoms', 'outerwear', 'footwear', 'accessories'],
        'avoid_categories': [],
        'preferred_fabrics': ['cotton', 'wool', 'denim'],
        'colors': ['all']
    },
    'cold': {
        'min_temp': 0,
        'max_temp': 10,
        'preferred_categories': ['tops', 'bottoms', 'outerwear', 'footwear', 'accessories'],
        'avoid_categories': ['shorts', 'sandals', 'tank_top'],
        'preferred_fabrics': ['wool', 'fleece', 'denim'],
        'colors': ['dark']
    },
    'freezing': {
        'max_temp': 0,
        'preferred_categories': ['tops', 'bottoms', 'outerwear', 'footwear', 'accessories'],
        'required_categories': ['outerwear'],
        'avoid_categories': ['shorts', 'sandals', 'tank_top', 'crop_top'],
        'preferred_fabrics': ['wool', 'down', 'fleece'],
        'colors': ['dark', 'neutral']
    }
}

# E-commerce partner links for missing items
ECOMMERCE_LINKS = {
    'tops': {
        't-shirt': 'https://www.amazon.com/s?k=t-shirt',
        'shirt': 'https://www.amazon.com/s?k=men+shirt',
        'blouse': 'https://www.amazon.com/s?k=blouse',
        'sweater': 'https://www.amazon.com/s?k=sweater',
        'hoodie': 'https://www.amazon.com/s?k=hoodie'
    },
    'bottoms': {
        'jeans': 'https://www.amazon.com/s?k=jeans',
        'pants': 'https://www.amazon.com/s?k=pants',
        'shorts': 'https://www.amazon.com/s?k=shorts',
        'skirt': 'https://www.amazon.com/s?k=skirt'
    },
    'outerwear': {
        'jacket': 'https://www.amazon.com/s?k=jacket',
        'coat': 'https://www.amazon.com/s?k=coat',
        'blazer': 'https://www.amazon.com/s?k=blazer'
    },
    'footwear': {
        'sneakers': 'https://www.amazon.com/s?k=sneakers',
        'boots': 'https://www.amazon.com/s?k=boots',
        'sandals': 'https://www.amazon.com/s?k=sandals',
        'heels': 'https://www.amazon.com/s?k=heels'
    },
    'dresses': {
        'dress': 'https://www.amazon.com/s?k=dress',
        'jumpsuit': 'https://www.amazon.com/s?k=jumpsuit'
    }
}

# Application settings
APP_NAME = 'VibeWear AI'
APP_VERSION = '1.0.0'
APP_DESCRIPTION = 'Intelligent Fashion Recommendation System'

# Email / SMTP Configuration
MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', 'on', '1']
MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'shahzab8250@gmail.com')
MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'ngagfuihebesphxv')
MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'APEXAORA <no-reply@vibewear.com>')