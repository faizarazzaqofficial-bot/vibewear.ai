"""
VibeWear AI - Wardrobe Routes
=============================
Handles wardrobe management: add, view, edit, delete clothing items.
"""

from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session
from models import db, ClothingItem
from utils import login_required, save_uploaded_file, delete_uploaded_file, FlashMessages
from config import CLOTHING_CATEGORIES, OCCASIONS

wardrobe_bp = Blueprint('wardrobe', __name__, url_prefix='/wardrobe')


@wardrobe_bp.route('/')
@login_required
def index():
    """
    Wardrobe Index Route
    ====================
    Displays all clothing items with filtering options.
    """
    user_id = session['user_id']
    
    # Get filter parameters
    category = request.args.get('category', '')
    color = request.args.get('color', '')
    occasion = request.args.get('occasion', '')
    search = request.args.get('search', '')
    
    # Build query
    query = ClothingItem.query.filter_by(user_id=user_id)
    
    if category:
        query = query.filter_by(category=category)
    if color:
        query = query.filter_by(color=color.lower())
    if occasion:
        query = query.filter_by(occasion=occasion)
    if search:
        query = query.filter(ClothingItem.name.ilike(f'%{search}%'))
    
    # Get items sorted by newest first
    items = query.order_by(ClothingItem.created_at.desc()).all()
    
    # Get unique colors for filter
    all_colors = db.session.query(ClothingItem.color).filter_by(user_id=user_id).distinct().all()
    colors = sorted([c[0] for c in all_colors if c[0]])
    
    return render_template('wardrobe/index.html',
                         items=items,
                         categories=CLOTHING_CATEGORIES,
                         occasions=OCCASIONS,
                         colors=colors,
                         selected_category=category,
                         selected_color=color,
                         selected_occasion=occasion,
                         search=search)


@wardrobe_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_item():
    """
    Add Clothing Item Route
    =======================
    Handles adding new clothing items to wardrobe.
    """
    user_id = session['user_id']
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '')
        subcategory = request.form.get('subcategory', '')
        color = request.form.get('color', '').strip().lower()
        secondary_color = request.form.get('secondary_color', '').strip().lower()
        pattern = request.form.get('pattern', '')
        material = request.form.get('material', '')
        season = request.form.get('season', '')
        occasion = request.form.get('occasion', '')
        notes = request.form.get('notes', '').strip()
        is_favorite = request.form.get('is_favorite') == 'on'
        
        # Validation
        errors = []
        if not name:
            errors.append('Item name is required')
        if not category:
            errors.append('Category is required')
        if not color:
            errors.append('Color is required')
        
        if errors:
            for error in errors:
                FlashMessages.error(error)
            return render_template('wardrobe/add.html',
                                 categories=CLOTHING_CATEGORIES,
                                 occasions=OCCASIONS,
                                 form_data=request.form)
        
        # Handle image upload
        image_filename = None
        file = None
        if 'image' in request.files and request.files['image'].filename:
            file = request.files['image']
        elif 'camera_image' in request.files and request.files['camera_image'].filename:
            file = request.files['camera_image']
            
        if file and file.filename:
            image_filename = save_uploaded_file(file, user_id)
            if not image_filename:
                FlashMessages.warning('Image upload failed. Item saved without image.')
        
        try:
            # Create new clothing item
            new_item = ClothingItem(
                user_id=user_id,
                name=name,
                category=category,
                subcategory=subcategory,
                color=color,
                secondary_color=secondary_color or None,
                pattern=pattern or None,
                material=material or None,
                season=season or None,
                occasion=occasion or None,
                image_url=image_filename,
                notes=notes or None,
                is_favorite=is_favorite
            )
            
            db.session.add(new_item)
            db.session.commit()
            
            FlashMessages.success(f'"{name}" added to your wardrobe!')
            return redirect(url_for('wardrobe.index'))
        
        except Exception as e:
            db.session.rollback()
            FlashMessages.error('An error occurred while saving. Please try again.')
            return render_template('wardrobe/add.html',
                                 categories=CLOTHING_CATEGORIES,
                                 occasions=OCCASIONS)
    
    return render_template('wardrobe/add.html',
                         categories=CLOTHING_CATEGORIES,
                         occasions=OCCASIONS)


@wardrobe_bp.route('/item/<int:item_id>')
@login_required
def view_item(item_id):
    """
    View Clothing Item Route
    ========================
    Displays detailed view of a single clothing item.
    """
    user_id = session['user_id']
    item = ClothingItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    return render_template('wardrobe/detail.html', item=item)


@wardrobe_bp.route('/item/<int:item_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_item(item_id):
    """
    Edit Clothing Item Route
    ========================
    Handles editing existing clothing items.
    """
    user_id = session['user_id']
    item = ClothingItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '')
        subcategory = request.form.get('subcategory', '')
        color = request.form.get('color', '').strip().lower()
        secondary_color = request.form.get('secondary_color', '').strip().lower()
        pattern = request.form.get('pattern', '')
        material = request.form.get('material', '')
        season = request.form.get('season', '')
        occasion = request.form.get('occasion', '')
        notes = request.form.get('notes', '').strip()
        is_favorite = request.form.get('is_favorite') == 'on'
        
        # Validation
        if not name or not category or not color:
            FlashMessages.error('Name, category, and color are required')
            return render_template('wardrobe/edit.html',
                                 item=item,
                                 categories=CLOTHING_CATEGORIES,
                                 occasions=OCCASIONS)
        
        try:
            # Update item
            item.name = name
            item.category = category
            item.subcategory = subcategory
            item.color = color
            item.secondary_color = secondary_color or None
            item.pattern = pattern or None
            item.material = material or None
            item.season = season or None
            item.occasion = occasion or None
            item.notes = notes or None
            item.is_favorite = is_favorite
            
            # Handle image upload
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename:
                    # Delete old image
                    if item.image_url:
                        delete_uploaded_file(item.image_url)
                    # Save new image
                    image_filename = save_uploaded_file(file, user_id)
                    if image_filename:
                        item.image_url = image_filename
            
            db.session.commit()
            FlashMessages.success('Item updated successfully!')
            return redirect(url_for('wardrobe.view_item', item_id=item.id))
        
        except Exception as e:
            db.session.rollback()
            FlashMessages.error('An error occurred while updating. Please try again.')
    
    return render_template('wardrobe/edit.html',
                         item=item,
                         categories=CLOTHING_CATEGORIES,
                         occasions=OCCASIONS)


@wardrobe_bp.route('/item/<int:item_id>/delete', methods=['POST'])
@login_required
def delete_item(item_id):
    """
    Delete Clothing Item Route
    ==========================
    Permanently removes a clothing item from wardrobe.
    """
    user_id = session['user_id']
    item = ClothingItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    try:
        # Delete associated image
        if item.image_url:
            delete_uploaded_file(item.image_url)
        
        # Delete item
        db.session.delete(item)
        db.session.commit()
        
        FlashMessages.success('Item removed from wardrobe')
    except Exception as e:
        db.session.rollback()
        FlashMessages.error('An error occurred. Please try again.')
    
    return redirect(url_for('wardrobe.index'))


@wardrobe_bp.route('/item/<int:item_id>/toggle-favorite', methods=['POST'])
@login_required
def toggle_favorite(item_id):
    """
    Toggle Favorite Route
    =====================
    AJAX endpoint to toggle favorite status.
    """
    user_id = session['user_id']
    item = ClothingItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    try:
        item.is_favorite = not item.is_favorite
        db.session.commit()
        
        return jsonify({
            'success': True,
            'is_favorite': item.is_favorite,
            'message': 'Added to favorites' if item.is_favorite else 'Removed from favorites'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An error occurred'
        }), 500


@wardrobe_bp.route('/item/<int:item_id>/mark-worn', methods=['POST'])
@login_required
def mark_worn(item_id):
    """
    Mark as Worn Route
    ==================
    Updates last worn date and wear count.
    """
    user_id = session['user_id']
    item = ClothingItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    try:
        item.mark_as_worn()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'wear_count': item.wear_count,
            'last_worn': item.last_worn.strftime('%B %d, %Y') if item.last_worn else None,
            'message': 'Marked as worn today'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An error occurred'
        }), 500


@wardrobe_bp.route('/api/stats')
@login_required
def get_wardrobe_stats():
    """
    API: Wardrobe Statistics
    ========================
    Returns wardrobe statistics as JSON.
    """
    user_id = session['user_id']
    
    # Category breakdown
    from sqlalchemy import func
    category_stats = db.session.query(
        ClothingItem.category,
        func.count(ClothingItem.id)
    ).filter_by(user_id=user_id).group_by(ClothingItem.category).all()
    
    # Color distribution
    color_stats = db.session.query(
        ClothingItem.color,
        func.count(ClothingItem.id)
    ).filter_by(user_id=user_id).group_by(ClothingItem.color).all()
    
    return jsonify({
        'total_items': ClothingItem.query.filter_by(user_id=user_id).count(),
        'categories': {cat: count for cat, count in category_stats},
        'colors': {color: count for color, count in color_stats}
    })