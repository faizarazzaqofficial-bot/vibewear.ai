"""
VibeWear AI - Outfit Routes
===========================
Handles outfit generation, saving, and management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session
from models import db, Outfit, ClothingItem, PurchaseLink
from utils import login_required, FlashMessages
from services import ai_engine, weather_service
from config import OCCASIONS, ECOMMERCE_LINKS

outfit_bp = Blueprint('outfit', __name__, url_prefix='/outfit')


@outfit_bp.route('/generator')
@login_required
def generator():
    """
    Outfit Generator Page
    =====================
    Main interface for generating AI outfit recommendations.
    """
    user_id = session['user_id']
    
    # Check if user has enough items
    wardrobe_count = ClothingItem.query.filter_by(user_id=user_id).count()
    
    if wardrobe_count < 2:
        FlashMessages.warning('Add at least 2 items to your wardrobe to generate outfits!')
        return redirect(url_for('wardrobe.add_item'))
    
    # Get weather data
    location = request.args.get('location', 'Lahore')
    weather_data = weather_service.get_weather(location)
    
    return render_template('outfit/generator.html',
                         occasions=OCCASIONS,
                         weather_data=weather_data,
                         location=location)


@outfit_bp.route('/generate', methods=['POST'])
@login_required
def generate():
    """
    Generate Outfits API
    ====================
    AJAX endpoint to generate outfit recommendations.
    """
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    
    # Get parameters
    occasion = request.form.get('occasion', 'casual')
    location = request.form.get('location', 'Lahore')
    count = int(request.form.get('count', 5))
    
    # Get weather data
    weather_data = weather_service.get_weather(location)
    
    # Generate outfits
    result = ai_engine.generate_outfits(
        user=user,
        weather_data=weather_data,
        occasion=occasion,
        count=min(count, 10)  # Limit to 10
    )
    
    if not result['success']:
        return jsonify({
            'success': False,
            'message': result['message']
        }), 400
    
    # Format for JSON response
    outfits_data = []
    if result['success']:
        for outfit in result['outfits']:
            outfits_data.append({
                'items': [item.to_dict() for item in outfit['items']],
                'score': outfit['score'],
                'confidence': outfit['confidence']
            })
            
    if not outfits_data:
        return jsonify({
            'success': False,
            'message': 'Could not generate valid outfits. Make sure you have at least a top and a bottom in your wardrobe!'
        })

    return jsonify({
        'success': True,
        'weather_category': result['weather_category'],
        'occasion': result['occasion'],
        'outfits': outfits_data,
        'missing_suggestions': result['missing_suggestions'],
        'weather_data': weather_data
    })


@outfit_bp.route('/save', methods=['POST'])
@login_required
def save_outfit():
    """
    Save Outfit Route
    =================
    Saves a generated outfit to user's collection.
    """
    user_id = session['user_id']
    
    name = request.form.get('name', '').strip()
    occasion = request.form.get('occasion', '')
    item_ids = request.form.getlist('item_ids[]')
    weather_condition = request.form.get('weather_condition', '')
    temperature = request.form.get('temperature', type=float)
    
    if not item_ids:
        return jsonify({
            'success': False,
            'message': 'No items selected for outfit'
        }), 400
    
    try:
        # Create new outfit
        outfit = Outfit(
            user_id=user_id,
            name=name or f'Outfit {datetime.now().strftime("%Y-%m-%d %H:%M")}',
            occasion=occasion,
            weather_condition=weather_condition,
            temperature=temperature,
            is_ai_generated=True
        )
        
        db.session.add(outfit)
        db.session.flush()  # Get outfit ID
        
        # Add items to outfit
        for item_id in item_ids:
            item = ClothingItem.query.filter_by(id=item_id, user_id=user_id).first()
            if item:
                outfit.add_item(item)
        
        # Generate purchase links for missing categories
        _generate_purchase_links(outfit, user_id)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'outfit_id': outfit.id,
            'message': 'Outfit saved successfully!'
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'An error occurred while saving'
        }), 500


def _generate_purchase_links(outfit, user_id):
    """Generate purchase links for missing item categories."""
    # Get categories present in outfit
    present_categories = set(item.category for item in outfit.items)
    
    # Essential categories
    essential = ['tops', 'bottoms', 'footwear']
    
    for category in essential:
        if category not in present_categories:
            # Get a random subcategory link
            if category in ECOMMERCE_LINKS:
                subcategory = list(ECOMMERCE_LINKS[category].keys())[0]
                url = ECOMMERCE_LINKS[category][subcategory]
                
                link = PurchaseLink(
                    outfit_id=outfit.id,
                    item_name=f'{subcategory.title()} (Suggested)',
                    item_category=category,
                    url=url,
                    retailer='Amazon'
                )
                db.session.add(link)


@outfit_bp.route('/my-outfits')
@login_required
def my_outfits():
    """
    My Outfits Route
    ================
    Displays all saved outfits.
    """
    user_id = session['user_id']
    
    # Get filter parameters
    occasion = request.args.get('occasion', '')
    
    # Build query
    query = Outfit.query.filter_by(user_id=user_id)
    
    if occasion:
        query = query.filter_by(occasion=occasion)
    
    outfits = query.order_by(Outfit.created_at.desc()).all()
    
    return render_template('outfit/my_outfits.html',
                         outfits=outfits,
                         occasions=OCCASIONS,
                         selected_occasion=occasion)


@outfit_bp.route('/outfit/<int:outfit_id>')
@login_required
def view_outfit(outfit_id):
    """
    View Outfit Route
    =================
    Displays detailed view of a saved outfit.
    """
    user_id = session['user_id']
    outfit = Outfit.query.filter_by(id=outfit_id, user_id=user_id).first_or_404()
    
    return render_template('outfit/detail.html', outfit=outfit)


@outfit_bp.route('/outfit/<int:outfit_id>/delete', methods=['POST'])
@login_required
def delete_outfit(outfit_id):
    """
    Delete Outfit Route
    ===================
    Removes a saved outfit.
    """
    user_id = session['user_id']
    outfit = Outfit.query.filter_by(id=outfit_id, user_id=user_id).first_or_404()
    
    try:
        db.session.delete(outfit)
        db.session.commit()
        FlashMessages.success('Outfit deleted')
    except Exception as e:
        db.session.rollback()
        FlashMessages.error('An error occurred')
    
    return redirect(url_for('outfit.my_outfits'))


@outfit_bp.route('/outfit/<int:outfit_id>/wear', methods=['POST'])
@login_required
def wear_outfit(outfit_id):
    """
    Wear Outfit Route
    =================
    Marks outfit and all items as worn today.
    """
    user_id = session['user_id']
    outfit = Outfit.query.filter_by(id=outfit_id, user_id=user_id).first_or_404()
    
    try:
        outfit.mark_as_worn()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Outfit marked as worn today!',
            'wear_count': outfit.wear_count
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An error occurred'
        }), 500


@outfit_bp.route('/outfit/<int:outfit_id>/toggle-favorite', methods=['POST'])
@login_required
def toggle_favorite(outfit_id):
    """
    Toggle Outfit Favorite Route
    ============================
    Toggles favorite status of an outfit.
    """
    user_id = session['user_id']
    outfit = Outfit.query.filter_by(id=outfit_id, user_id=user_id).first_or_404()
    
    try:
        outfit.is_favorite = not outfit.is_favorite
        db.session.commit()
        
        return jsonify({
            'success': True,
            'is_favorite': outfit.is_favorite
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An error occurred'
        }), 500


@outfit_bp.route('/quick-generate')
@login_required
def quick_generate():
    """
    Quick Generate Route
    ====================
    Generates a single outfit quickly for dashboard.
    """
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    
    location = request.args.get('location', 'Lahore')
    weather_data = weather_service.get_weather(location)
    result = ai_engine.generate_outfits(user, weather_data, count=1)
    
    if result['success'] and result['outfits']:
        outfit = result['outfits'][0]
        return jsonify({
            'success': True,
            'outfit': {
                'score': outfit['score'],
                'confidence': outfit['confidence'],
                'items': [item.to_dict() for item in outfit['items']]
            }
        })
    
    return jsonify({
        'success': False,
        'message': 'Could not generate outfit'
    })


# Import User model at the end to avoid circular imports
from models import User
from datetime import datetime