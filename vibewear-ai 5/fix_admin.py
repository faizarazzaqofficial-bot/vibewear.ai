"""
VibeWear AI - Admin Account Fix Script
=======================================
Run this script once on any machine to create or reset the admin account.
Usage: python fix_admin.py
"""

import sqlite3
import os
import sys

# ── CONFIG ──────────────────────────────────────────────────────────────────
ADMIN_EMAIL    = "zaibzaib7490@gmail.com"
ADMIN_NAME     = "shahzaib shahzad"
ADMIN_PASSWORD = "Admin@1234"
DB_PATH        = os.path.join(os.path.dirname(__file__), "vibewear.db")
# ────────────────────────────────────────────────────────────────────────────

try:
    from werkzeug.security import generate_password_hash, check_password_hash
except ImportError:
    print("[ERROR] werkzeug is not installed.")
    print("        Run:  pip install werkzeug")
    sys.exit(1)


def fix_admin():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database not found at: {DB_PATH}")
        print("        Make sure you run this script from inside the vibewear-ai folder.")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Make sure is_admin column exists (older installs may not have it)
    try:
        c.execute("ALTER TABLE user ADD COLUMN is_admin BOOLEAN DEFAULT 0")
        print("[INFO] Added missing 'is_admin' column to user table.")
    except sqlite3.OperationalError:
        pass  # Column already exists — that's fine

    # Check if admin user already exists
    c.execute("SELECT id, email FROM user WHERE email = ?", (ADMIN_EMAIL,))
    existing = c.fetchone()

    new_hash = generate_password_hash(ADMIN_PASSWORD, method="pbkdf2:sha256")

    if existing:
        # Update existing user → reset password + grant admin
        c.execute(
            "UPDATE user SET password_hash = ?, is_admin = 1, is_active = 1 WHERE email = ?",
            (new_hash, ADMIN_EMAIL),
        )
        conn.commit()
        print(f"[OK] Existing user '{ADMIN_EMAIL}' updated.")
        print(f"     - is_admin  : True")
        print(f"     - is_active : True")
        print(f"     - password  : reset to '{ADMIN_PASSWORD}'")
    else:
        # Create a brand-new admin user
        c.execute(
            "INSERT INTO user (email, password_hash, name, is_admin, is_active, style_preferences) VALUES (?, ?, ?, 1, 1, '{}')",
            (ADMIN_EMAIL, new_hash, ADMIN_NAME),
        )
        conn.commit()
        print(f"[OK] New admin user created.")
        print(f"     - email     : {ADMIN_EMAIL}")
        print(f"     - name      : {ADMIN_NAME}")
        print(f"     - password  : {ADMIN_PASSWORD}")

    # Final verification
    c.execute("SELECT id, email, is_admin, is_active FROM user WHERE email = ?", (ADMIN_EMAIL,))
    row = c.fetchone()
    verify_ok = check_password_hash(new_hash, ADMIN_PASSWORD)

    conn.close()

    print()
    print("=" * 50)
    print("  ADMIN ACCOUNT READY")
    print("=" * 50)
    print(f"  URL      : http://localhost:5000/auth/login")
    print(f"  Email    : {ADMIN_EMAIL}")
    print(f"  Password : {ADMIN_PASSWORD}")
    print(f"  Dashboard: http://localhost:5000/admin")
    print("=" * 50)
    print(f"  DB Check : ID={row[0]} | is_admin={row[2]} | is_active={row[3]}")
    print(f"  Pwd Check: {'PASS' if verify_ok else 'FAIL'}")
    print("=" * 50)
    print()
    print("[DONE] Now run the app:  python app.py")


if __name__ == "__main__":
    fix_admin()
