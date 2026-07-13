"""
ExpenseFlow — Profile & Settings Routes
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from app.profile import profile_bp
from app.services.user_service import UserService
from app.models.activity_log import ActivityLog
from app.extensions import db
from app.utils.helpers import CURRENCY_MAP, sanitize_string


@profile_bp.route("/")
@login_required
def index():
    """User profile page."""
    logs = (
        ActivityLog.query.filter_by(user_id=current_user.id)
        .order_by(ActivityLog.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template("profile/index.html", logs=logs)


@profile_bp.route("/update", methods=["POST"])
@login_required
def update():
    """Update profile information."""
    full_name = sanitize_string(request.form.get("full_name", ""), 100)
    bio = sanitize_string(request.form.get("bio", ""), 500)
    currency = request.form.get("currency", "USD")
    symbol = CURRENCY_MAP.get(currency, "$")
    monthly_budget_raw = request.form.get("monthly_budget", "0")

    try:
        monthly_budget = max(0.0, float(monthly_budget_raw))
    except ValueError:
        monthly_budget = 0.0

    # Handle avatar upload
    if "avatar" in request.files:
        file = request.files["avatar"]
        if file and file.filename:
            try:
                UserService.save_avatar(current_user, file)
            except ValueError as e:
                flash(str(e), "danger")

    UserService.update_profile(
        current_user,
        full_name=full_name,
        bio=bio,
        currency=currency,
        currency_symbol=symbol,
        monthly_budget=monthly_budget,
    )
    flash("Profile updated successfully! ✅", "success")
    return redirect(url_for("profile.index"))


@profile_bp.route("/settings")
@login_required
def settings():
    """Settings page."""
    return render_template(
        "profile/settings.html",
        currency_map=CURRENCY_MAP,
    )


@profile_bp.route("/change-password", methods=["POST"])
@login_required
def change_password():
    """Change user password."""
    current_pw = request.form.get("current_password", "")
    new_pw = request.form.get("new_password", "")
    confirm_pw = request.form.get("confirm_password", "")

    if not current_user.check_password(current_pw):
        flash("Current password is incorrect.", "danger")
        return redirect(url_for("profile.settings"))
    if len(new_pw) < 8:
        flash("New password must be at least 8 characters.", "danger")
        return redirect(url_for("profile.settings"))
    if new_pw != confirm_pw:
        flash("Passwords do not match.", "danger")
        return redirect(url_for("profile.settings"))

    UserService.change_password(current_user, new_pw)
    flash("Password changed successfully! 🔒", "success")
    return redirect(url_for("profile.settings"))


@profile_bp.route("/theme", methods=["POST"])
@login_required
def toggle_theme():
    """Persist theme preference (called via AJAX)."""
    data = request.get_json(silent=True) or {}
    theme = data.get("theme", "dark")
    UserService.update_theme(current_user, theme)
    return jsonify({"status": "ok", "theme": theme})
