"""
VibeWear AI - Main Routes
=========================
Handles main pages: index, dashboard, and general navigation.
"""

from flask import Blueprint, render_template, session, request, jsonify, redirect, url_for, flash
from models import User, ClothingItem, Outfit
from utils import login_required
from services import weather_service, ai_engine

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """
    Landing Page Route
    ==================
    Shows landing page for non-logged in users.
    Redirects to dashboard for logged in users.
    """
    if 'user_id' in session:
        return redirect('/dashboard')
    return render_template('index.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Dashboard Route
    ===============
    Main user dashboard with overview of wardrobe, outfits, and recommendations.
    """
    user_id = session['user_id']
    user = User.query.get_or_404(user_id)
    
    # Get wardrobe stats
    wardrobe_count = user.get_wardrobe_count()
    outfit_count = user.get_outfit_count()
    
    # Get recent items
    recent_items = user.clothing_items.order_by(
        ClothingItem.created_at.desc()
    ).limit(4).all()
    
    # Get favorite outfits
    favorite_outfits = user.outfits.filter_by(is_favorite=True).limit(3).all()
    
    # Get weather data
    location = request.args.get('location')
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    weather_data = None
    
    if location:
        weather_data = weather_service.get_weather(location)
        if not weather_data:
            flash(f"Could not find weather data for '{location}'. Falling back to coordinates or default.", 'warning')
            
    # Fallback if no location or if location search failed
    if not weather_data:
        if lat is not None and lon is not None:
            weather_data = weather_service.get_weather(lat=lat, lon=lon)
            
    # Final fallback if all else fails
    if not weather_data:
        weather_data = weather_service.get_weather('Lahore')
    
    # Get quick outfit recommendation
    quick_outfit = None
    if wardrobe_count >= 2:
        result = ai_engine.generate_outfits(user, weather_data, count=1)
        if result['success']:
            quick_outfit = result['outfits'][0] if result['outfits'] else None
    
    # Wardrobe analysis
    wardrobe_analysis = ai_engine.analyze_wardrobe(user)
    
    return render_template('dashboard.html',
                         user=user,
                         wardrobe_count=wardrobe_count,
                         outfit_count=outfit_count,
                         recent_items=recent_items,
                         favorite_outfits=favorite_outfits,
                         weather_data=weather_data,
                         quick_outfit=quick_outfit,
                         wardrobe_analysis=wardrobe_analysis)


@main_bp.route('/about')
def about():
    """About page route."""
    return render_template('about.html')


@main_bp.route('/features')
def features():
    """Features page route."""
    return render_template('features.html')


@main_bp.route('/api/weather')
@login_required
def update_weather():
    """
    API endpoint to update weather based on coordinates.
    """
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if lat is None or lon is None:
        return jsonify({'success': False, 'error': 'Missing coordinates'}), 400
        
    weather_data = weather_service.get_weather(lat=lat, lon=lon)
    
    if not weather_data:
        return jsonify({'success': False, 'error': 'Failed to fetch weather'}), 500
        
    return jsonify({
        'success': True,
        'weather': weather_data
    })