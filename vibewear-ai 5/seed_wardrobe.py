"""
Seed Wardrobe Script
====================
Seeds wardrobe clothing items with images for the user ayyansaeed27@gmail.com.
Creates the user if they don't exist.

Usage:
    python seed_wardrobe.py
"""

from app import app, db
from models import User, ClothingItem
from werkzeug.security import generate_password_hash

TARGET_EMAIL = "ayyansaeed27@gmail.com"
DEFAULT_PASSWORD = "password"
DEFAULT_NAME = "Ayyan Saeed"

with app.app_context():
    # Find or create the user
    user = User.query.filter_by(email=TARGET_EMAIL).first()
    if not user:
        user = User(
            email=TARGET_EMAIL,
            name=DEFAULT_NAME,
            password_hash=generate_password_hash(DEFAULT_PASSWORD, method='pbkdf2:sha256')
        )
        db.session.add(user)
        db.session.commit()
        print(f"[+] Created new user: {TARGET_EMAIL}")
    else:
        print(f"[=] User already exists: {TARGET_EMAIL} (id={user.id})")

    # Clear existing wardrobe items for this user to avoid duplicates
    existing = ClothingItem.query.filter_by(user_id=user.id).count()
    if existing > 0:
        ClothingItem.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        print(f"[-] Cleared {existing} existing wardrobe items for {TARGET_EMAIL}")

    # Seed wardrobe items with real Unsplash images
    wardrobe_items = [
        # ── TOPS ──────────────────────────────────────────────
        ClothingItem(
            user_id=user.id,
            name="Classic White T-Shirt",
            category="tops",
            subcategory="t-shirt",
            color="white",
            material="cotton",
            season="summer",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Navy Blue Polo",
            category="tops",
            subcategory="polo",
            color="navy",
            material="cotton",
            season="summer",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1581655353564-df123a1eb820?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Gray Crewneck Sweater",
            category="tops",
            subcategory="sweater",
            color="gray",
            material="wool",
            season="winter",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1620799140188-3b2a02fd9a77?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Black Hoodie",
            category="tops",
            subcategory="hoodie",
            color="black",
            material="cotton",
            season="winter",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Light Blue Oxford Shirt",
            category="tops",
            subcategory="shirt",
            color="light_blue",
            material="cotton",
            season="all-season",
            occasion="business_casual",
            image_url="https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=800&q=80"
        ),

        # ── BOTTOMS ───────────────────────────────────────────
        ClothingItem(
            user_id=user.id,
            name="Classic Blue Jeans",
            category="bottoms",
            subcategory="jeans",
            color="blue",
            material="denim",
            season="all-season",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1542272604-780c8d4514be?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Khaki Chinos",
            category="bottoms",
            subcategory="pants",
            color="khaki",
            material="cotton",
            season="all-season",
            occasion="business_casual",
            image_url="https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Black Slim Trousers",
            category="bottoms",
            subcategory="pants",
            color="black",
            material="polyester",
            season="all-season",
            occasion="formal",
            image_url="https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Beige Cargo Shorts",
            category="bottoms",
            subcategory="shorts",
            color="beige",
            material="cotton",
            season="summer",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1591195853828-11db59a44f6b?w=800&q=80"
        ),

        # ── OUTERWEAR ─────────────────────────────────────────
        ClothingItem(
            user_id=user.id,
            name="Black Leather Jacket",
            category="outerwear",
            subcategory="jacket",
            color="black",
            material="leather",
            season="winter",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1520975954732-57dd22299614?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Navy Blazer",
            category="outerwear",
            subcategory="blazer",
            color="navy",
            material="wool",
            season="all-season",
            occasion="business_casual",
            image_url="https://images.unsplash.com/photo-1593030761757-71fae45fa0e7?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Olive Green Parka",
            category="outerwear",
            subcategory="coat",
            color="green",
            material="nylon",
            season="winter",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1551028719-0c14107127b8?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Denim Jacket",
            category="outerwear",
            subcategory="jacket",
            color="blue",
            material="denim",
            season="spring",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1576871337622-98d48d1cf531?w=800&q=80"
        ),

        # ── DRESSES ───────────────────────────────────────────
        ClothingItem(
            user_id=user.id,
            name="Red Floral Summer Dress",
            category="dresses",
            subcategory="dress",
            color="red",
            pattern="floral",
            material="chiffon",
            season="summer",
            occasion="party",
            image_url="https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Elegant Black Evening Gown",
            category="dresses",
            subcategory="gown",
            color="black",
            material="silk",
            season="all-season",
            occasion="formal",
            image_url="https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=800&q=80"
        ),

        # ── FOOTWEAR ──────────────────────────────────────────
        ClothingItem(
            user_id=user.id,
            name="White Canvas Sneakers",
            category="footwear",
            subcategory="sneakers",
            color="white",
            material="canvas",
            season="all-season",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1549298916-b41d501d3772?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Black Oxford Shoes",
            category="footwear",
            subcategory="shoes",
            color="black",
            material="leather",
            season="all-season",
            occasion="formal",
            image_url="https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Brown Leather Boots",
            category="footwear",
            subcategory="boots",
            color="brown",
            material="leather",
            season="winter",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1608256246200-53e635b5b65f?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Red Running Shoes",
            category="footwear",
            subcategory="sneakers",
            color="red",
            material="mesh",
            season="all-season",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&q=80"
        ),

        # ── ACCESSORIES ───────────────────────────────────────
        ClothingItem(
            user_id=user.id,
            name="Aviator Sunglasses",
            category="accessories",
            subcategory="sunglasses",
            color="gold",
            material="metal",
            season="summer",
            occasion="casual",
            image_url="https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=800&q=80"
        ),
        ClothingItem(
            user_id=user.id,
            name="Minimalist Silver Watch",
            category="accessories",
            subcategory="watch",
            color="silver",
            material="stainless_steel",
            season="all-season",
            occasion="business_casual",
            image_url="https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800&q=80"
        ),
    ]

    db.session.add_all(wardrobe_items)
    db.session.commit()

    print(f"\n[✓] Successfully seeded {len(wardrobe_items)} wardrobe items for {TARGET_EMAIL}")
    print(f"    Categories: tops(5), bottoms(4), outerwear(4), dresses(2), footwear(4), accessories(2)")
    print(f"\n    Login credentials:")
    print(f"    Email:    {TARGET_EMAIL}")
    print(f"    Password: {DEFAULT_PASSWORD}")
