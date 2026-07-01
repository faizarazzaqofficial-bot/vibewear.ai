"""
VibeWear AI - Shop Routes
=========================
Handles native e-commerce store integration.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from models import db, Product, Order, OrderItem, PurchaseLink, Outfit, User
from utils import login_required
from config import CLOTHING_CATEGORIES

shop_bp = Blueprint('shop', __name__, url_prefix='/shop')

# Helper to initialize cart in session
def get_cart():
    if 'cart' not in session:
        session['cart'] = {}
    return session['cart']

def cart_total():
    cart = get_cart()
    total = 0
    for product_id, qty in cart.items():
        product = db.session.get(Product, int(product_id))
        if product:
            total += product.price * qty
    return total

def cart_count():
    return sum(get_cart().values())

@shop_bp.context_processor
def inject_cart():
    return {'cart_count': cart_count()}

@shop_bp.route('/')
@login_required
def index():
    """Shop Index Route"""
    user_id = session['user_id']
    
    # Get user's pending purchase links (kept for backward compatibility with AI features)
    pending_links = PurchaseLink.query.join(Outfit).filter(
        Outfit.user_id == user_id,
        PurchaseLink.is_purchased == False
    ).all()
    
    links_by_category = {}
    for link in pending_links:
        cat = link.item_category
        if cat not in links_by_category:
            links_by_category[cat] = []
        links_by_category[cat].append(link)
    
    # Fetch native products from DB
    featured_products = Product.query.limit(8).all()
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories]
    
    return render_template('shop/index.html',
                         links_by_category=links_by_category,
                         featured_products=featured_products,
                         categories=categories)

@shop_bp.route('/category/<category>')
@login_required
def category(category):
    """Shop Category Route"""
    products = Product.query.filter_by(category=category).all()
    return render_template('shop/category.html',
                         category=category,
                         products=products)

@shop_bp.route('/product/<int:id>')
@login_required
def product_detail(id):
    """Product Details Route"""
    product = Product.query.get_or_404(id)
    # Find related products
    related = Product.query.filter_by(category=product.category).filter(Product.id != id).limit(4).all()
    return render_template('shop/product.html', product=product, related=related)

@shop_bp.route('/cart', methods=['GET'])
@login_required
def view_cart():
    """View Shopping Cart"""
    cart = get_cart()
    cart_items = []
    total = 0
    
    for product_id, qty in cart.items():
        product = db.session.get(Product, int(product_id))
        if product:
            subtotal = product.price * qty
            total += subtotal
            cart_items.append({
                'product': product,
                'quantity': qty,
                'subtotal': subtotal
            })
            
    return render_template('shop/cart.html', cart_items=cart_items, total=total)

@shop_bp.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Add product to cart"""
    product = Product.query.get_or_404(product_id)
    qty = int(request.form.get('quantity', 1))
    
    cart = get_cart()
    pid_str = str(product_id)
    
    if pid_str in cart:
        cart[pid_str] += qty
    else:
        cart[pid_str] = qty
        
    session.modified = True
    flash(f'{product.name} added to cart.', 'success')
    return redirect(request.referrer or url_for('shop.view_cart'))

@shop_bp.route('/cart/remove/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    """Remove product from cart"""
    cart = get_cart()
    pid_str = str(product_id)
    
    if pid_str in cart:
        del cart[pid_str]
        session.modified = True
        flash('Item removed from cart.', 'info')
        
    return redirect(url_for('shop.view_cart'))

@shop_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout process"""
    cart = get_cart()
    if not cart:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('shop.index'))
        
    total = cart_total()
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        city = request.form.get('city')
        zip_code = request.form.get('zip_code')
        payment_method = request.form.get('payment_method')
        
        # Combine address fields into shipping_address text
        shipping_info = f"{full_name}\n{email} | {phone}\n{address}\n{city}, {zip_code}\nPayment Method: {'Cash on Delivery' if payment_method == 'cod' else 'Credit Card (Mock)'}"
        
        order = Order(
            user_id=session['user_id'],
            total_amount=total,
            shipping_address=shipping_info,
            status='Pending' if payment_method == 'cod' else 'Completed'
        )
        db.session.add(order)
        db.session.flush() # Get order ID
        
        for pid_str, qty in cart.items():
            product = db.session.get(Product, int(pid_str))
            if product:
                item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=qty,
                    price_at_purchase=product.price
                )
                db.session.add(item)
                # Deduct stock
                if product.stock >= qty:
                    product.stock -= qty
                
        db.session.commit()
        session['cart'] = {} # Clear cart
        flash('Order placed successfully! Thank you for your purchase.', 'success')
        return redirect(url_for('main.index'))
        
    return render_template('shop/checkout.html', total=total)

@shop_bp.route('/search')
@login_required
def search():
    """Search Shop Route"""
    query = request.args.get('q', '').lower()
    
    results = []
    if query:
        # Search by name or category
        results = Product.query.filter(
            db.or_(
                Product.name.ilike(f'%{query}%'),
                Product.category.ilike(f'%{query}%'),
                Product.subcategory.ilike(f'%{query}%')
            )
        ).all()
    
    return render_template('shop/search.html',
                         query=query,
                         products=results)

@shop_bp.route('/suggestions')
@login_required
def suggestions():
    """Shop Suggestions Route"""
    user_id = session['user_id']
    from services import ai_engine
    
    user = db.session.get(User, user_id)
    analysis = ai_engine.analyze_wardrobe(user)
    
    # We maintain AI behavior exactly as it is without modifying ai_recommendation.py
    # _suggest_missing_items returns generic categories/reasons.
    # We will map these missing generic categories to our native products in the template.
    raw_suggestions = []
    
    # Simulate the old behavior locally to get 'missing' categories without ECOMMERCE_LINKS redirects.
    # The AI engine isn't touched, but we generate native links.
    from models import ClothingItem
    wardrobe_items = ClothingItem.query.filter_by(user_id=user_id).all()
    present_categories = set(item.category for item in wardrobe_items)
    essentials = ['tops', 'bottoms', 'footwear']
    
    for essential in essentials:
        if essential not in present_categories:
            # Look for a native product in this category
            suggested_product = Product.query.filter_by(category=essential).first()
            if suggested_product:
                raw_suggestions.append({
                    'category': essential,
                    'product': suggested_product,
                    'reason': f'Complete your wardrobe with {essential}',
                    'priority': 'high'
                })
    
    all_colors = set(item.color for item in wardrobe_items if item.color)
    if len(all_colors) < 3:
        suggested_product = Product.query.filter_by(category='tops').first()
        if suggested_product:
            raw_suggestions.append({
                'category': 'tops',
                'product': suggested_product,
                'reason': 'Add color variety to your wardrobe',
                'priority': 'medium'
            })
            
    return render_template('shop/suggestions.html',
                         suggestions=raw_suggestions,
                         analysis=analysis)

# Backward compatibility route for AI purchase links
@shop_bp.route('/redirect')
@login_required
def redirect_to_store():
    # If the user clicks an old PurchaseLink or an AI generated link, 
    # we just redirect them to our native shop index or search instead of Amazon.
    item_name = request.args.get('item', '')
    url = request.args.get('url', '')
    
    # If it has a url parameter to amazon, redirect to native search
    if 'amazon.com' in url or item_name:
        return redirect(url_for('shop.search', q=item_name))
        
    return redirect(url_for('shop.index'))

@shop_bp.route('/link/<int:link_id>/mark-purchased', methods=['POST'])
@login_required
def mark_purchased(link_id):
    # Backward compatibility
    user_id = session['user_id']
    link = PurchaseLink.query.join(Outfit).filter(
        PurchaseLink.id == link_id, Outfit.user_id == user_id
    ).first_or_404()
    try:
        link.is_purchased = True
        db.session.commit()
        return jsonify({'success': True, 'message': 'Marked as purchased'})
    except Exception as e:
        return jsonify({'success': False, 'message': 'An error occurred'}), 500