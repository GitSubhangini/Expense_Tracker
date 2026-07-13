"""
ExpenseFlow — Authentication Routes
Handles registration, login, logout, and password reset UI.
"""
from datetime import datetime
from flask import (
    render_template, redirect, url_for, flash,
    request, session
)
from flask_login import login_user, logout_user, login_required, current_user

from app.auth import auth_bp
from app.extensions import db, limiter
from app.models.user import User
from app.models.category import Category
from app.models.activity_log import ActivityLog


# ── Registration ──────────────────────────────────────────────────────────────

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """User registration."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        full_name = request.form.get("full_name", "").strip()

        # Validation
        errors = []
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters.")
        if not email or "@" not in email:
            errors.append("A valid email is required.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if User.query.filter_by(username=username).first():
            errors.append("Username already taken.")
        if User.query.filter_by(email=email).first():
            errors.append("Email already registered.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "auth/register.html",
                username=username, email=email, full_name=full_name
            )

        # Create user
        user = User(
            username=username,
            email=email,
            full_name=full_name or username,
            email_verified=True,  # skip email verification for now
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        # Seed default categories (idempotent)
        _seed_categories()

        # Log activity
        log = ActivityLog(
            user_id=user.id,
            action="auth.register",
            description=f"New user registered: {username}",
            ip_address=request.remote_addr,
        )
        db.session.add(log)
        db.session.commit()

        login_user(user)
        flash(f"Welcome to ExpenseFlow, {user.display_name}! 🎉", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth/register.html")


# ── Login ─────────────────────────────────────────────────────────────────────

@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("20 per minute")
def login():
    """User login."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()  # email or username
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember_me"))

        # Lookup by email or username
        user = User.query.filter(
            (User.email == identifier.lower()) | (User.username == identifier)
        ).first()

        if not user or not user.check_password(password):
            flash("Invalid credentials. Please try again.", "danger")
            return render_template("auth/login.html", identifier=identifier)

        if not user.is_active:
            flash("Your account has been deactivated.", "danger")
            return render_template("auth/login.html")

        user.last_login = datetime.utcnow()
        db.session.commit()

        login_user(user, remember=remember)

        log = ActivityLog(
            user_id=user.id,
            action="auth.login",
            description=f"User logged in from {request.remote_addr}",
            ip_address=request.remote_addr,
        )
        db.session.add(log)
        db.session.commit()

        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return redirect(url_for("main.dashboard"))

    return render_template("auth/login.html")


# ── Logout ────────────────────────────────────────────────────────────────────

@auth_bp.route("/logout")
@login_required
def logout():
    """Log the user out and clear the session."""
    log = ActivityLog(
        user_id=current_user.id,
        action="auth.logout",
        description="User logged out",
        ip_address=request.remote_addr,
    )
    db.session.add(log)
    db.session.commit()

    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


# ── Password Reset (UI only) ──────────────────────────────────────────────────

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """Password reset request page (email sending is a stub)."""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()
        # Always show the same message to prevent user enumeration
        flash(
            "If that email is registered, you'll receive reset instructions shortly.",
            "info",
        )
        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html")


# ── Helpers ───────────────────────────────────────────────────────────────────

def _seed_categories() -> None:
    """Insert default categories if the table is empty."""
    if Category.query.count() > 0:
        return
    defaults = [
        {"name": "Food & Dining",     "icon": "🍔", "color": "#f97316"},
        {"name": "Travel",            "icon": "✈️",  "color": "#3b82f6"},
        {"name": "Shopping",          "icon": "🛍️",  "color": "#a855f7"},
        {"name": "Bills & Utilities", "icon": "🧾", "color": "#ef4444"},
        {"name": "Entertainment",     "icon": "🎬", "color": "#ec4899"},
        {"name": "Health & Fitness",  "icon": "💪", "color": "#10b981"},
        {"name": "Education",         "icon": "📚", "color": "#6366f1"},
        {"name": "Others",            "icon": "📦", "color": "#6b7280"},
    ]
    for cat in defaults:
        db.session.add(Category(**cat))
    db.session.commit()
