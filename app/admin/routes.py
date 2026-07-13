"""
ExpenseFlow — Admin Routes
Restricted to is_admin=True users.
"""
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from app.admin import admin_bp
from app.utils.decorators import admin_required
from app.models.user import User
from app.models.expense import Expense
from app.models.category import Category
from app.models.activity_log import ActivityLog
from app.extensions import db
from sqlalchemy import func


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    now = datetime.utcnow()

    total_users    = User.query.count()
    total_expenses = Expense.query.count()
    total_revenue  = db.session.query(func.sum(Expense.amount)).scalar() or 0
    active_users   = User.query.filter_by(is_active=True).count()

    # Top spenders
    top_spenders = (
        db.session.query(
            User.username, User.full_name,
            func.sum(Expense.amount).label("total"),
            func.count(Expense.id).label("count"),
        )
        .join(Expense, Expense.user_id == User.id)
        .filter(
            func.extract("year",  Expense.date) == now.year,
            func.extract("month", Expense.date) == now.month,
        )
        .group_by(User.id)
        .order_by(func.sum(Expense.amount).desc())
        .limit(5)
        .all()
    )

    # Monthly platform totals (12 months)
    monthly = []
    for m in range(1, 13):
        t = db.session.query(func.sum(Expense.amount)).filter(
            func.extract("year",  Expense.date) == now.year,
            func.extract("month", Expense.date) == m,
        ).scalar() or 0
        monthly.append({"month": m, "total": float(t)})

    # Recent activity
    recent_logs = (
        ActivityLog.query
        .order_by(ActivityLog.created_at.desc())
        .limit(15)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_expenses=total_expenses,
        total_revenue=float(total_revenue),
        active_users=active_users,
        top_spenders=top_spenders,
        monthly=monthly,
        recent_logs=recent_logs,
        now=now,
    )


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    page = request.args.get("page", 1, type=int)
    q    = request.args.get("q", "")
    query = User.query
    if q:
        query = query.filter(
            (User.username.ilike(f"%{q}%")) | (User.email.ilike(f"%{q}%"))
        )
    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=20)
    return render_template("admin/users.html", pagination=pagination, q=q)


@admin_bp.route("/users/<int:uid>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_user(uid: int):
    user = db.session.get(User, uid)
    if user and user.id != current_user.id:
        user.is_active = not user.is_active
        db.session.commit()
        flash(f"User {user.username} {'activated' if user.is_active else 'deactivated'}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/categories")
@login_required
@admin_required
def categories():
    cats = Category.query.order_by(Category.name).all()
    return render_template("admin/categories.html", categories=cats)


@admin_bp.route("/categories/add", methods=["POST"])
@login_required
@admin_required
def add_category():
    name  = request.form.get("name", "").strip()
    icon  = request.form.get("icon", "📦")
    color = request.form.get("color", "#6b7280")
    if not name:
        flash("Category name is required.", "danger")
    elif Category.query.filter_by(name=name).first():
        flash("Category already exists.", "warning")
    else:
        db.session.add(Category(name=name, icon=icon, color=color))
        db.session.commit()
        flash(f"Category '{name}' added!", "success")
    return redirect(url_for("admin.categories"))
