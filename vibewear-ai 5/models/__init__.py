"""
VibeWear AI - Database Models
=============================
SQLAlchemy ORM models for the application.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

# Initialize SQLAlchemy
db = SQLAlchemy()

# Association table for many-to-many relationship between Outfit and ClothingItem
outfit_items = db.Table('outfit_items',
    db.Column('outfit_id', db.Integer, db.ForeignKey('outfit.id'), primary_key=True),
    db.Column('item_id', db.Integer, db.ForeignKey('clothing_item.id'), primary_key=True)
)


class User(db.Model):
    """
    User Model
    ==========
    Stores user account information and preferences.
    
    Relationships:
        - clothing_items: One-to-Many (User owns multiple clothing items)
        - outfits: One-to-Many (User has multiple saved outfits)
    """
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    style_preferences = db.Column(db.Text, default='{}')  # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    
    # Relationships
    clothing_items = db.relationship('ClothingItem', backref='owner', lazy='dynamic',
                                     cascade='all, delete-orphan')
    outfits = db.relationship('Outfit', backref='owner', lazy='dynamic',
                              cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='user', lazy='dynamic',
                             cascade='all, delete-orphan')
    
    def __init__(self, email, password_hash, name, style_preferences=None):
        self.email = email
        self.password_hash = password_hash
        self.name = name
        self.style_preferences = json.dumps(style_preferences or {})
    
    def get_style_preferences(self):
        """Parse and return style preferences as dictionary."""
        try:
            return json.loads(self.style_preferences)
        except json.JSONDecodeError:
            return {}
    
    def set_style_preferences(self, preferences):
        """Store style preferences as JSON string."""
        self.style_preferences = json.dumps(preferences)
    
    def get_wardrobe_count(self):
        """Return total number of clothing items in user's wardrobe."""
        return self.clothing_items.count()
    
    def get_outfit_count(self):
        """Return total number of saved outfits."""
        return self.outfits.count()
    
    def to_dict(self):
        """Convert user object to dictionary."""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'style_preferences': self.get_style_preferences(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_admin': self.is_admin,
            'wardrobe_count': self.get_wardrobe_count(),
            'outfit_count': self.get_outfit_count()
        }
    
    def __repr__(self):
        return f'<User {self.email}>'


class ClothingItem(db.Model):
    """
    ClothingItem Model
    ==================
    Stores information about individual clothing items in user's wardrobe.
    
    Relationships:
        - owner: Many-to-One (Item belongs to one user)
        - outfits: Many-to-Many (Item can be part of multiple outfits)
    """
    __tablename__ = 'clothing_item'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)  # tops, bottoms, etc.
    subcategory = db.Column(db.String(50))  # t-shirt, jeans, etc.
    color = db.Column(db.String(50), nullable=False, index=True)
    secondary_color = db.Column(db.String(50))
    pattern = db.Column(db.String(50))  # solid, striped, floral, etc.
    material = db.Column(db.String(50))  # cotton, wool, etc.
    season = db.Column(db.String(50))  # summer, winter, all-season
    occasion = db.Column(db.String(50))  # casual, formal, etc.
    image_url = db.Column(db.String(255))
    last_worn = db.Column(db.DateTime)
    wear_count = db.Column(db.Integer, default=0)
    is_favorite = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    # Many-to-many relationship with outfits
    outfits = db.relationship('Outfit', secondary=outfit_items, back_populates='items')
    
    def __init__(self, user_id, name, category, color, **kwargs):
        self.user_id = user_id
        self.name = name
        self.category = category
        self.color = color.lower().replace(' ', '_')
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def mark_as_worn(self):
        """Update last worn date and increment wear count."""
        self.last_worn = datetime.utcnow()
        self.wear_count += 1
    
    def get_image_path(self):
        """Return full image path or default placeholder."""
        if self.image_url:
            if self.image_url.startswith('http'):
                return self.image_url
            return f'/static/images/uploads/{self.image_url}'
        return '/static/images/placeholder-clothing.png'
    
    def to_dict(self):
        """Convert clothing item to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'category': self.category,
            'subcategory': self.subcategory,
            'color': self.color,
            'secondary_color': self.secondary_color,
            'pattern': self.pattern,
            'material': self.material,
            'season': self.season,
            'occasion': self.occasion,
            'image_url': self.get_image_path(),
            'last_worn': self.last_worn.isoformat() if self.last_worn else None,
            'wear_count': self.wear_count,
            'is_favorite': self.is_favorite,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'notes': self.notes
        }
    
    def __repr__(self):
        return f'<ClothingItem {self.name} ({self.category})>'


class Outfit(db.Model):
    """
    Outfit Model
    ============
    Stores generated or user-created outfit combinations.
    
    Relationships:
        - owner: Many-to-One (Outfit belongs to one user)
        - items: Many-to-Many (Outfit contains multiple clothing items)
        - purchase_links: One-to-Many (Outfit can have multiple purchase suggestions)
    """
    __tablename__ = 'outfit'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    name = db.Column(db.String(100))
    occasion = db.Column(db.String(50), index=True)
    weather_condition = db.Column(db.String(50))
    temperature = db.Column(db.Float)
    is_ai_generated = db.Column(db.Boolean, default=False)
    ai_confidence_score = db.Column(db.Float)
    is_favorite = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_worn = db.Column(db.DateTime)
    wear_count = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text)
    
    # Many-to-many relationship with clothing items
    items = db.relationship('ClothingItem', secondary=outfit_items, back_populates='outfits')
    
    # One-to-many relationship with purchase links
    purchase_links = db.relationship('PurchaseLink', backref='outfit', lazy='dynamic',
                                     cascade='all, delete-orphan')
    
    def __init__(self, user_id, name=None, occasion=None, weather_condition=None, **kwargs):
        self.user_id = user_id
        self.name = name or f'Outfit {datetime.utcnow().strftime("%Y-%m-%d")}'
        self.occasion = occasion
        self.weather_condition = weather_condition
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def add_item(self, item):
        """Add a clothing item to this outfit."""
        if item not in self.items:
            self.items.append(item)
    
    def remove_item(self, item):
        """Remove a clothing item from this outfit."""
        if item in self.items:
            self.items.remove(item)
    
    def mark_as_worn(self):
        """Update last worn date and increment wear count."""
        self.last_worn = datetime.utcnow()
        self.wear_count += 1
        # Also mark all items as worn
        for item in self.items:
            item.mark_as_worn()
    
    def get_total_value(self):
        """Calculate estimated total value of outfit (placeholder logic)."""
        return len(self.items) * 50  # Simplified estimation
    
    def to_dict(self):
        """Convert outfit to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'occasion': self.occasion,
            'weather_condition': self.weather_condition,
            'temperature': self.temperature,
            'is_ai_generated': self.is_ai_generated,
            'ai_confidence_score': self.ai_confidence_score,
            'is_favorite': self.is_favorite,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_worn': self.last_worn.isoformat() if self.last_worn else None,
            'wear_count': self.wear_count,
            'items': [item.to_dict() for item in self.items],
            'item_count': len(self.items),
            'notes': self.notes
        }
    
    def __repr__(self):
        return f'<Outfit {self.name}>'


class PurchaseLink(db.Model):
    """
    PurchaseLink Model
    ==================
    Stores e-commerce links for missing items in outfits.
    
    Relationships:
        - outfit: Many-to-One (Link belongs to one outfit)
    """
    __tablename__ = 'purchase_link'
    
    id = db.Column(db.Integer, primary_key=True)
    outfit_id = db.Column(db.Integer, db.ForeignKey('outfit.id'), nullable=False, index=True)
    item_name = db.Column(db.String(100), nullable=False)
    item_category = db.Column(db.String(50), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    price = db.Column(db.String(50))
    retailer = db.Column(db.String(100))
    image_url = db.Column(db.String(255))
    is_purchased = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, outfit_id, item_name, item_category, url, **kwargs):
        self.outfit_id = outfit_id
        self.item_name = item_name
        self.item_category = item_category
        self.url = url
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def to_dict(self):
        """Convert purchase link to dictionary."""
        return {
            'id': self.id,
            'outfit_id': self.outfit_id,
            'item_name': self.item_name,
            'item_category': self.item_category,
            'url': self.url,
            'price': self.price,
            'retailer': self.retailer,
            'image_url': self.image_url,
            'is_purchased': self.is_purchased,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<PurchaseLink {self.item_name}>'


class WeatherCache(db.Model):
    """
    WeatherCache Model
    ==================
    Caches weather API responses to reduce API calls.
    """
    __tablename__ = 'weather_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    location = db.Column(db.String(100), nullable=False, index=True)
    data = db.Column(db.Text, nullable=False)  # JSON string
    cached_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    
    def __init__(self, location, data, expires_at):
        self.location = location
        self.data = data
        self.expires_at = expires_at
    
    def is_expired(self):
        """Check if cached weather data has expired."""
        return datetime.utcnow() > self.expires_at
    
    def get_data(self):
        """Parse and return weather data as dictionary."""
        try:
            return json.loads(self.data)
        except json.JSONDecodeError:
            return {}


class Product(db.Model):
    """
    Product Model
    =============
    Stores information about products available in the store.
    """
    __tablename__ = 'product'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    category = db.Column(db.String(50), nullable=False, index=True)
    subcategory = db.Column(db.String(50))
    image_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    order_items = db.relationship('OrderItem', backref='product', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'stock': self.stock,
            'category': self.category,
            'subcategory': self.subcategory,
            'image_url': self.image_url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Product {self.name}>'


class Order(db.Model):
    """
    Order Model
    ===========
    Stores user orders.
    """
    __tablename__ = 'order'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    status = db.Column(db.String(50), default='Pending') # Pending, Completed, Cancelled
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    shipping_address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    items = db.relationship('OrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'status': self.status,
            'total_amount': self.total_amount,
            'shipping_address': self.shipping_address,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'items': [item.to_dict() for item in self.items]
        }
        
    def __repr__(self):
        return f'<Order {self.id} for User {self.user_id}>'


class OrderItem(db.Model):
    """
    OrderItem Model
    ===============
    Stores individual items in an order.
    """
    __tablename__ = 'order_item'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    price_at_purchase = db.Column(db.Float, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'price_at_purchase': self.price_at_purchase,
            'product_name': self.product.name if self.product else None
        }
        
    def __repr__(self):
        return f'<OrderItem {self.product_id} x {self.quantity}>'


def init_db(app):
    """
    Initialize the database with the Flask app context.
    Creates all tables if they don't exist.
    """
    db.init_app(app)
    with app.app_context():
        db.create_all()
        print("[OK] Database initialized successfully!")


def get_db_session():
    """Get a database session for manual operations."""
    return db.session