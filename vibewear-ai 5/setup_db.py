import sqlite3
import os

# Alter table for SQLite to add is_admin if it doesn't exist
db_path = os.path.join(os.path.dirname(__file__), 'vibewear.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()
try:
    c.execute('ALTER TABLE user ADD COLUMN is_admin BOOLEAN DEFAULT 0')
    print("Added is_admin to user table")
except sqlite3.OperationalError as e:
    print(f"Skipped adding column: {e}")
conn.commit()
conn.close()

# Use app context to create new tables
from app import app, db
from models import User, Product, ClothingItem
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()
    print("Created missing tables")
    
    # Make first user admin for testing
    user = User.query.first()
    if not user:
        user = User(email="test@example.com", name="Test User", password_hash=generate_password_hash("password", method='pbkdf2:sha256'))
        user.is_admin = True
        db.session.add(user)
        db.session.commit()
        print(f"Created test user {user.email}")
    else:
        user.is_admin = True
        db.session.commit()
        print(f"Set user {user.email} as admin")
        
    # Clear existing clothing items to re-seed cleanly
    ClothingItem.query.delete()
    db.session.commit()

    wardrobe_items = [
        ClothingItem(user_id=user.id, name="Favorite Blue Jeans", category="bottoms", subcategory="jeans", color="blue", material="denim", season="all-season", occasion="casual", image_url="https://images.unsplash.com/photo-1542272604-780c8d4514be?w=800&q=80"),
        ClothingItem(user_id=user.id, name="White Cotton Tee", category="tops", subcategory="t-shirt", color="white", material="cotton", season="summer", occasion="casual", image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800&q=80"),
        ClothingItem(user_id=user.id, name="Black Leather Jacket", category="outerwear", subcategory="jacket", color="black", material="leather", season="winter", occasion="casual", image_url="https://images.unsplash.com/photo-1520975954732-57dd22299614?w=800&q=80"),
        ClothingItem(user_id=user.id, name="Red Floral Dress", category="dresses", subcategory="dress", color="red", pattern="floral", season="summer", occasion="party", image_url="https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=800&q=80"),
        ClothingItem(user_id=user.id, name="Gray Hoodie", category="tops", subcategory="hoodie", color="gray", material="cotton", season="winter", occasion="casual", image_url="https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=800&q=80"),
        ClothingItem(user_id=user.id, name="Khaki Chinos", category="bottoms", subcategory="pants", color="khaki", material="cotton", season="all-season", occasion="business_casual", image_url="https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?w=800&q=80"),
        ClothingItem(user_id=user.id, name="Navy Blue Blazer", category="outerwear", subcategory="blazer", color="navy", material="wool", season="all-season", occasion="business_casual", image_url="https://images.unsplash.com/photo-1593030761757-71fae45fa0e7?w=800&q=80"),
        ClothingItem(user_id=user.id, name="White Sneakers", category="footwear", subcategory="sneakers", color="white", material="canvas", season="all-season", occasion="casual", image_url="https://images.unsplash.com/photo-1549298916-b41d501d3772?w=800&q=80"),
        ClothingItem(user_id=user.id, name="Black Oxford Shoes", category="footwear", subcategory="shoes", color="black", material="leather", season="all-season", occasion="formal", image_url="https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=800&q=80"),
    ]
    
    db.session.add_all(wardrobe_items)
    db.session.commit()
    print(f"Seeded {len(wardrobe_items)} clothing items for user {user.email}.")
    
    # Clear existing products to re-seed cleanly
    Product.query.delete()
    db.session.commit()

    products = [
        # TOPS
        Product(name="Basic White T-Shirt", price=19.99, stock=50, category="tops", subcategory="t-shirt", description="Essential white tee.", image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800&q=80"),
        Product(name="Black Polo Shirt", price=29.99, stock=40, category="tops", subcategory="polo", description="Classic black polo for everyday wear.", image_url="https://images.unsplash.com/photo-1581655353564-df123a1eb820?w=800&q=80"),
        Product(name="Cozy Knit Sweater", price=59.99, stock=20, category="tops", subcategory="sweater", description="Warm and comfortable for cool days.", image_url="https://images.unsplash.com/photo-1620799140188-3b2a02fd9a77?w=800&q=80"),
        # BOTTOMS
        Product(name="Blue Denim Jeans", price=49.99, stock=30, category="bottoms", subcategory="jeans", description="Classic blue denim.", image_url="https://images.unsplash.com/photo-1542272604-780c8d4514be?w=800&q=80"),
        Product(name="Chino Pants", price=39.99, stock=35, category="bottoms", subcategory="pants", description="Versatile khaki chinos.", image_url="https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?w=800&q=80"),
        Product(name="Summer Shorts", price=24.99, stock=60, category="bottoms", subcategory="shorts", description="Breathable cotton shorts.", image_url="https://images.unsplash.com/photo-1591195853828-11db59a44f6b?w=800&q=80"),
        # OUTERWEAR
        Product(name="Black Leather Jacket", price=129.99, stock=10, category="outerwear", subcategory="jacket", description="Premium leather jacket.", image_url="https://images.unsplash.com/photo-1520975954732-57dd22299614?w=800&q=80"),
        Product(name="Winter Puffer Coat", price=89.99, stock=15, category="outerwear", subcategory="coat", description="Keep warm during freezing temperatures.", image_url="https://images.unsplash.com/photo-1551028719-0c14107127b8?w=800&q=80"),
        Product(name="Casual Denim Jacket", price=69.99, stock=25, category="outerwear", subcategory="jacket", description="A timeless denim layer.", image_url="https://images.unsplash.com/photo-1576871337622-98d48d1cf531?w=800&q=80"),
        # DRESSES
        Product(name="Summer Floral Dress", price=45.99, stock=20, category="dresses", subcategory="dress", description="Light and breezy floral pattern.", image_url="https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=800&q=80"),
        Product(name="Elegant Evening Gown", price=149.99, stock=5, category="dresses", subcategory="gown", description="Stunning gown for special events.", image_url="https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=800&q=80"),
        Product(name="Casual Midi Dress", price=55.99, stock=18, category="dresses", subcategory="dress", description="Perfect for day-to-day casual wear.", image_url="https://images.unsplash.com/photo-1612336307429-8a898d10e223?w=800&q=80"),
        # FOOTWEAR
        Product(name="White Sneakers", price=79.99, stock=40, category="footwear", subcategory="sneakers", description="Clean, versatile sneakers.", image_url="https://images.unsplash.com/photo-1549298916-b41d501d3772?w=800&q=80"),
        Product(name="Leather Boots", price=119.99, stock=12, category="footwear", subcategory="boots", description="Durable and stylish leather boots.", image_url="https://images.unsplash.com/photo-1608256246200-53e635b5b65f?w=800&q=80"),
        Product(name="Running Shoes", price=89.99, stock=30, category="footwear", subcategory="sneakers", description="High performance athletic wear.", image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&q=80"),
        # ACCESSORIES
        Product(name="Classic Sunglasses", price=25.99, stock=50, category="accessories", subcategory="sunglasses", description="UV protection with style.", image_url="https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=800&q=80"),
        Product(name="Leather Wallet", price=35.99, stock=20, category="accessories", subcategory="wallet", description="Genuine leather bi-fold wallet.", image_url="https://images.unsplash.com/photo-1627123424574-724758594e93?w=800&q=80"),
        Product(name="Minimalist Watch", price=150.00, stock=8, category="accessories", subcategory="watch", description="Sleek, minimalist timepiece.", image_url="https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800&q=80"),
        # ACTIVEWEAR
        Product(name="Gym T-Shirt", price=22.99, stock=60, category="activewear", subcategory="workout_shirt", description="Moisture wicking athletic tee.", image_url="https://images.unsplash.com/photo-1581655353564-df123a1eb820?w=800&q=80"),
        Product(name="Yoga Pants", price=34.99, stock=45, category="activewear", subcategory="yoga_pants", description="Flexible and comfortable.", image_url="https://images.unsplash.com/photo-1506606401543-2e73709cebfc?w=800&q=80"),
        Product(name="Sports Bra", price=29.99, stock=35, category="activewear", subcategory="sports_bra", description="High-support activewear.", image_url="https://images.unsplash.com/photo-1620706857370-e1b9770e8bb1?w=800&q=80"),
        # SLEEPWEAR
        Product(name="Silk Pajama Set", price=69.99, stock=15, category="sleepwear", subcategory="pajamas", description="Luxurious silk sleepwear.", image_url="https://images.unsplash.com/photo-1544453835-23c316719b98?w=800&q=80"),
        Product(name="Plush Robe", price=45.99, stock=25, category="sleepwear", subcategory="robe", description="Extra soft and cozy robe.", image_url="https://images.unsplash.com/photo-1515562141207-7a8efbc75a1e?w=800&q=80"),
        Product(name="Cotton Sleep Shirt", price=19.99, stock=40, category="sleepwear", subcategory="sleep_shirt", description="Lightweight breathable cotton.", image_url="https://images.unsplash.com/photo-1585487000160-6ebcfceb0d03?w=800&q=80"),
        # SWIMWEAR
        Product(name="One-Piece Swimsuit", price=39.99, stock=30, category="swimwear", subcategory="swimsuit", description="Elegant one-piece design.", image_url="https://images.unsplash.com/photo-1564859228273-274232fdb516?w=800&q=80"),
        Product(name="Bikini Set", price=44.99, stock=25, category="swimwear", subcategory="bikini", description="Two-piece summer set.", image_url="https://images.unsplash.com/photo-1554228965-4fbf50b91e98?w=800&q=80"),
        Product(name="Swim Trunks", price=29.99, stock=35, category="swimwear", subcategory="swim_trunks", description="Quick-dry swimming trunks.", image_url="https://images.unsplash.com/photo-1507682520764-93453a69b605?w=800&q=80"),
        # SUITS
        Product(name="Tailored Navy Suit", price=299.99, stock=5, category="suits", subcategory="suit", description="Professional business attire.", image_url="https://images.unsplash.com/photo-1593030761757-71fae45fa0e7?w=800&q=80"),
        Product(name="Black Tuxedo", price=349.99, stock=3, category="suits", subcategory="tuxedo", description="For black tie events.", image_url="https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=800&q=80"),
        Product(name="Gray Business Suit", price=259.99, stock=6, category="suits", subcategory="suit", description="Versatile gray two-piece.", image_url="https://images.unsplash.com/photo-1594938298596-eb5fd3f5b9d7?w=800&q=80")
    ]
    
    db.session.add_all(products)
    db.session.commit()
    print(f"Seeded {len(products)} products across 10 categories.")
