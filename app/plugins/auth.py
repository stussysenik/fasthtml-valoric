"""
Auth plugin — session-based user authentication.

Uses FastHTML's built-in session management (signed cookie).
No external dependencies.
"""

import hashlib, secrets
from fasthtml.common import *

# ---------------------------------------------------------------------------
# Password hashing (PBKDF2 — no bcrypt dependency needed)
# ---------------------------------------------------------------------------
def _hash_password(password, salt=None):
    """Hash a password with PBKDF2-SHA256."""
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${pw_hash}"

def _verify_password(password, stored):
    """Verify a password against a stored hash."""
    if '$' not in stored:
        return False
    salt = stored.split('$')[0]
    return _hash_password(password, salt) == stored

def _gen_id():
    """Generate a short user ID."""
    return secrets.token_urlsafe(12)

# ---------------------------------------------------------------------------
# Auth helpers (call from route handlers)
# ---------------------------------------------------------------------------
def get_current_user(session):
    """Get the current user dict from session, or None."""
    user_id = session.get('user_id')
    if not user_id:
        return None
    from .db import get_db
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if not row:
        return None
    return dict(row)

def login_user(session, email, password):
    """Attempt to log in. Returns user dict or None."""
    from .db import get_db
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not row:
        return None
    user = dict(row)
    if not _verify_password(password, user['password_hash']):
        return None
    session['user_id'] = user['id']
    return user

def register_user(session, email, password):
    """Register a new user. Returns user dict or raises ValueError."""
    from .db import get_db, init_db
    init_db()
    db = get_db()
    # Check if email exists
    existing = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
    if existing:
        raise ValueError("Email already registered")
    user_id = _gen_id()
    pw_hash = _hash_password(password)
    from datetime import datetime
    db.execute(
        "INSERT INTO users (id, email, password_hash, plan, created) VALUES (?,?,?,?,?)",
        (user_id, email, pw_hash, 'free', datetime.now().isoformat())
    )
    db.commit()
    session['user_id'] = user_id
    return {'id': user_id, 'email': email, 'plan': 'free'}

def logout_user(session):
    """Log out the current user."""
    session.clear()

def require_user(session):
    """Get current user or return redirect response."""
    from fasthtml.common import Redirect
    user = get_current_user(session)
    if not user:
        return Redirect('/login')
    return user

# ---------------------------------------------------------------------------
# UI components
# ---------------------------------------------------------------------------
def auth_nav(session):
    """Render the auth-aware nav bar."""
    user = get_current_user(session)
    if user:
        return Div(
            A("← Dashboard", href="/dashboard", cls="btn"),
            Span(user['email'], style="font-family:monospace;font-size:12px;color:#8a8a93;"),
            A("Logout", href="/logout", cls="btn"),
            cls="topbar",
        )
    return Div(
        A("← Home", href="/", cls="btn"),
        A("Login", href="/login", cls="btn"),
        A("Sign up", href="/register", cls="btn btn-accent"),
        cls="topbar",
    )

def login_form(return_to="/dashboard", error: str = None):
    """Render the login form."""
    error_msg = None
    if error == "invalid":
        error_msg = Div("Invalid email or password. Please try again.", cls="error-msg", role="alert")
    return Div(
        H1("Welcome back"),
        P("Log in to your StoryFrames account.", cls="sub"),
        error_msg,
        Form(
            Label("Email", Input(name="email", type="email", required=True, placeholder="you@example.com", aria_required="true")),
            Label("Password", Input(name="password", type="password", required=True, aria_required="true")),
            Button("Log in →", cls="btn btn-accent", style="margin-top:16px;"),
            hx_post="/login", hx_swap="none",
        ),
        P(A("Create an account →", href="/register"), style="margin-top:20px;font-size:13px;"),
        cls="wrap",
        style="max-width:420px;margin:80px auto;",
    )

def register_form(error: str = None):
    """Render the registration form."""
    error_msg = None
    if error == "password_short":
        error_msg = Div("Password must be at least 8 characters.", cls="error-msg", role="alert")
    elif error == "email_taken":
        error_msg = Div("That email is already registered. Try logging in.", cls="error-msg", role="alert")
    return Div(
        H1("Create your account"),
        P("Start building generative stories.", cls="sub"),
        error_msg,
        Form(
            Label("Email", Input(name="email", type="email", required=True, placeholder="you@example.com", aria_required="true")),
            Label("Password", Input(name="password", type="password", required=True, minlength="8", placeholder="Min 8 characters", aria_required="true")),
            Button("Create account →", cls="btn btn-accent", style="margin-top:16px;"),
            hx_post="/register", hx_swap="none",
        ),
        P(A("Already have an account? Log in →", href="/login"), style="margin-top:20px;font-size:13px;"),
        cls="wrap",
        style="max-width:420px;margin:80px auto;",
    )
