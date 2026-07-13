"""
ExpenseFlow — Custom Decorators
"""
from functools import wraps
from flask import abort, redirect, url_for, flash
from flask_login import current_user


def admin_required(f):
    """Restrict route to admin users only."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def verified_required(f):
    """Restrict route to users with verified email."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.email_verified:
            flash("Please verify your email address first.", "warning")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return decorated
