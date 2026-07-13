"""
ExpenseFlow — Notification Routes
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from app.notifications import notifications_bp
from app.services.notification_service import NotificationService


@notifications_bp.route("/")
@login_required
def index():
    notifications = NotificationService.get_for_user(current_user.id, limit=50)
    unread = NotificationService.unread_count(current_user.id)
    return render_template(
        "notifications/index.html",
        notifications=notifications,
        unread=unread,
    )


@notifications_bp.route("/<int:nid>/read", methods=["POST"])
@login_required
def mark_read(nid: int):
    NotificationService.mark_read(nid, current_user.id)
    return jsonify({"ok": True})


@notifications_bp.route("/read-all", methods=["POST"])
@login_required
def mark_all_read():
    count = NotificationService.mark_all_read(current_user.id)
    flash(f"Marked {count} notification(s) as read.", "success")
    return redirect(url_for("notifications.index"))


@notifications_bp.route("/api/count")
@login_required
def api_count():
    return jsonify({"unread": NotificationService.unread_count(current_user.id)})
