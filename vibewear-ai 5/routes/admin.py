"""
VibeWear AI - Admin Routes
==========================
Handles e-commerce store administration and product management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
import os
from werkzeug.utils import secure_filename
from models import db, Product, Order, User
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login', next=request.url))
        
        user = db.session.get(User, session['user_id'])
        if not user or not user.is_admin:
            flash('You do not have permission to access the admin dashboard.', 'error')
            return redirect(url_for('main.index'))
            
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/')
@admin_required
def index():
    """Admin Dashboard Overview"""
    product_count = Product.query.count()
    order_count = Order.query.count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    
    # Calculate revenue
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0.0
    
    return render_template('admin/index.html', 
                           product_count=product_count,
                           order_count=order_count,
                           recent_orders=recent_orders,
                           total_revenue=total_revenue)


@admin_bp.route('/products')
@admin_required
def products():
    """List all products"""
    products = Product.query.all()
    return render_template('admin/products.html', products=products)


@admin_bp.route('/product/new', methods=['GET', 'POST'])
@admin_required
def product_new():
    """Create a new product"""
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price', 0))
        stock = int(request.form.get('stock', 0))
        category = request.form.get('category')
        subcategory = request.form.get('subcategory')
        
        image_file = request.files.get('image')
        if image_file and image_file.filename:
            filename = secure_filename(image_file.filename)
            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'products')
            os.makedirs(upload_folder, exist_ok=True)
            image_file.save(os.path.join(upload_folder, filename))
            image_url = url_for('static', filename=f'uploads/products/{filename}')
        else:
            image_url = request.form.get('image_url')
        
        product = Product(
            name=name,
            description=description,
            price=price,
            stock=stock,
            category=category,
            subcategory=subcategory,
            image_url=image_url
        )
        db.session.add(product)
        db.session.commit()
        
        flash('Product created successfully!', 'success')
        return redirect(url_for('admin.products'))
        
    return render_template('admin/product_form.html', product=None)


@admin_bp.route('/product/<int:id>/edit', methods=['GET', 'POST'])
@admin_required
def product_edit(id):
    """Edit an existing product"""
    product = Product.query.get_or_404(id)
    
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price', 0))
        product.stock = int(request.form.get('stock', 0))
        product.category = request.form.get('category')
        product.subcategory = request.form.get('subcategory')
        
        image_file = request.files.get('image')
        if image_file and image_file.filename:
            filename = secure_filename(image_file.filename)
            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'products')
            os.makedirs(upload_folder, exist_ok=True)
            image_file.save(os.path.join(upload_folder, filename))
            product.image_url = url_for('static', filename=f'uploads/products/{filename}')
        elif request.form.get('image_url'):
            product.image_url = request.form.get('image_url')
        
        db.session.commit()
        
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.products'))
        
    return render_template('admin/product_form.html', product=product)


@admin_bp.route('/product/<int:id>/delete', methods=['POST'])
@admin_required
def product_delete(id):
    """Delete a product"""
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin.products'))


@admin_bp.route('/orders')
@admin_required
def orders():
    """List all orders"""
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)


@admin_bp.route('/order/<int:id>')
@admin_required
def order_details(id):
    """View details of a specific order"""
    order = Order.query.get_or_404(id)
    return render_template('admin/order_details.html', order=order)


@admin_bp.route('/order/<int:id>/status', methods=['POST'])
@admin_required
def update_order_status(id):
    """Update order status"""
    order = Order.query.get_or_404(id)
    status = request.form.get('status')
    if status in ['Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled']:
        order.status = status
        db.session.commit()
        flash(f'Order #{id} status updated to {status}', 'success')
    return redirect(url_for('admin.orders'))
