import hashlib
import secrets
import uuid
from datetime import datetime, timezone, timedelta
from backend.database import query_one, execute, transaction
from backend.config import ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_NAME, ADMIN_MOBILE

def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    """Generate PBKDF2 HMAC SHA-256 hash and salt for password."""
    if not salt:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100_000
    ).hex()
    return pw_hash, salt

def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verify password against stored PBKDF2 hash and salt."""
    check_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(check_hash, stored_hash)

def generate_session_token() -> str:
    """Generate a secure cryptographic session token."""
    return secrets.token_urlsafe(32)

def create_session(user_id: str, role: str, hours: int = 48) -> dict:
    """Create a persistent session in the database."""
    token = generate_session_token()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=hours)
    execute(
        "INSERT INTO sessions (token, user_id, role, expires_at) VALUES (?, ?, ?, ?)",
        (token, user_id, role, expires_at.isoformat())
    )
    return {
        "token": token,
        "role": role,
        "expires_at": expires_at.isoformat()
    }

def get_session(token: str) -> dict | None:
    """Validate a session token and return user details."""
    if not token:
        return None
    session = query_one(
        """SELECT s.token, s.user_id, s.role, s.expires_at, p.full_name, p.email, p.mobile_number
           FROM sessions s
           JOIN profiles p ON s.user_id = p.id
           WHERE s.token = ?""",
        (token,)
    )
    if not session:
        return None
    
    # Check expiration
    expires = datetime.fromisoformat(session['expires_at'])
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > expires:
        execute("DELETE FROM sessions WHERE token = ?", (token,))
        return None
    
    return session

def destroy_session(token: str):
    """Log out a session."""
    execute("DELETE FROM sessions WHERE token = ?", (token,))

def register_customer(full_name: str, email: str, password: str, mobile_number: str) -> dict:
    """Register a new customer account."""
    existing = query_one("SELECT id FROM profiles WHERE email = ?", (email.lower(),))
    if existing:
        raise ValueError("An account with this email already exists.")
    
    user_id = str(uuid.uuid4())
    pw_hash, salt = hash_password(password)
    role_id = str(uuid.uuid4())
    
    operations = [
        ("INSERT INTO profiles (id, full_name, email, mobile_number, password_hash, password_salt) VALUES (?, ?, ?, ?, ?, ?)",
         (user_id, full_name.strip(), email.lower().strip(), mobile_number.strip(), pw_hash, salt)),
        ("INSERT INTO user_roles (id, user_id, role) VALUES (?, ?, 'customer')",
         (role_id, user_id))
    ]
    transaction(operations)
    
    session = create_session(user_id, 'customer')
    return {
        "user": {
            "id": user_id,
            "full_name": full_name.strip(),
            "email": email.lower().strip(),
            "mobile_number": mobile_number.strip(),
            "role": "customer"
        },
        "session": session
    }

def login_user(email: str, password: str, required_role: str = None) -> dict:
    """Authenticate a user (customer or admin) and return token."""
    profile = query_one(
        """SELECT p.*, r.role
           FROM profiles p
           JOIN user_roles r ON p.id = r.user_id
           WHERE LOWER(p.email) = ?""",
        (email.lower().strip(),)
    )
    if not profile:
        raise ValueError("Invalid email or password.")
    
    if not verify_password(password, profile['password_hash'], profile['password_salt']):
        raise ValueError("Invalid email or password.")
    
    if required_role and profile['role'] != required_role:
        raise PermissionError(f"Access restricted. Account does not have '{required_role}' privileges.")
    
    session = create_session(profile['id'], profile['role'])
    return {
        "user": {
            "id": profile['id'],
            "full_name": profile['full_name'],
            "email": profile['email'],
            "mobile_number": profile['mobile_number'],
            "role": profile['role']
        },
        "session": session
    }

def ensure_admin_exists():
    """Ensure at least one admin account exists."""
    admin = query_one(
        """SELECT p.id FROM profiles p 
           JOIN user_roles r ON p.id = r.user_id 
           WHERE r.role = 'admin' LIMIT 1"""
    )
    if not admin:
        user_id = str(uuid.uuid4())
        pw_hash, salt = hash_password(ADMIN_PASSWORD)
        role_id = str(uuid.uuid4())
        operations = [
            ("INSERT INTO profiles (id, full_name, email, mobile_number, password_hash, password_salt) VALUES (?, ?, ?, ?, ?, ?)",
             (user_id, ADMIN_NAME, ADMIN_EMAIL.lower(), ADMIN_MOBILE, pw_hash, salt)),
            ("INSERT INTO user_roles (id, user_id, role) VALUES (?, ?, 'admin')",
             (role_id, user_id))
        ]
        transaction(operations)
        print(f"[AUTH] Initialized secure admin user: {ADMIN_EMAIL}")

def update_admin_credentials(admin_user_id: str, current_password: str, new_email: str = None, new_password: str = None, new_name: str = None) -> dict:
    """Safely update admin email, password, and name after verifying current password."""
    profile = query_one("SELECT * FROM profiles WHERE id = ?", (admin_user_id,))
    if not profile:
        raise ValueError("Admin profile not found.")
    
    if not verify_password(current_password, profile['password_hash'], profile['password_salt']):
        raise ValueError("Current password is incorrect.")
    
    updates = []
    params = []
    
    if new_email and new_email.strip().lower() != profile['email']:
        existing = query_one("SELECT id FROM profiles WHERE LOWER(email) = ? AND id != ?", (new_email.strip().lower(), admin_user_id))
        if existing:
            raise ValueError("This email is already registered to another account.")
        updates.append("email = ?")
        params.append(new_email.strip().lower())
    
    if new_password:
        if len(new_password) < 6:
            raise ValueError("New password must be at least 6 characters.")
        pw_hash, salt = hash_password(new_password)
        updates.append("password_hash = ?")
        params.append(pw_hash)
        updates.append("password_salt = ?")
        params.append(salt)
    
    if new_name and new_name.strip():
        updates.append("full_name = ?")
        params.append(new_name.strip())
        
    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(admin_user_id)
        sql = f"UPDATE profiles SET {', '.join(updates)} WHERE id = ?"
        execute(sql, tuple(params))
        
    updated = query_one("SELECT id, full_name, email, mobile_number FROM profiles WHERE id = ?", (admin_user_id,))
    return {
        "message": "Admin credentials updated successfully!",
        "user": updated
    }

def reset_admin_password_public(admin_email: str, current_password: str, new_password: str) -> dict:
    """Allow an admin to safely change their password directly from the admin login portal."""
    target_email = (admin_email or ADMIN_EMAIL).strip().lower()
    admin = query_one(
        """SELECT p.* FROM profiles p 
           JOIN user_roles r ON p.id = r.user_id 
           WHERE r.role = 'admin' AND LOWER(p.email) = ? LIMIT 1""",
        (target_email,)
    )
    if not admin:
        admin = query_one(
            """SELECT p.* FROM profiles p 
               JOIN user_roles r ON p.id = r.user_id 
               WHERE r.role = 'admin' LIMIT 1"""
        )
    if not admin:
        raise ValueError("Admin account not found in database.")

    if not verify_password(current_password, admin['password_hash'], admin['password_salt']):
        raise ValueError("Current admin password is incorrect. Please enter the current valid password.")

    if not new_password or len(new_password) < 6:
        raise ValueError("New password must be at least 6 characters long.")

    pw_hash, salt = hash_password(new_password)
    execute(
        "UPDATE profiles SET password_hash = ?, password_salt = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (pw_hash, salt, admin['id'])
    )
    return {
        "message": "Admin password updated successfully! You can now log in with your new password.",
        "email": admin['email']
    }
