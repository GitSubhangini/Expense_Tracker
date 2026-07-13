"""
ExpenseFlow — REST API Routes (v1)
JWT-authenticated endpoints for mobile/third-party clients.
"""
from datetime import datetime

from flask import request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity
)

from app.api import api_bp
from app.extensions import db, limiter
from app.models.user import User
from app.models.category import Category
from app.services.expense_service import ExpenseService
from app.services.analytics_service import AnalyticsService
from app.utils.helpers import json_success, json_error, parse_date, sanitize_string


# ── Auth ──────────────────────────────────────────────────────────────────────

@api_bp.route("/auth/register", methods=["POST"])
@limiter.limit("10 per hour")
def api_register():
    """Register a new user and return JWT tokens."""
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    full_name = str(data.get("full_name", "")).strip()

    if not username or not email or not password:
        return json_error("username, email, and password are required.", 400)
    if len(password) < 8:
        return json_error("Password must be at least 8 characters.", 400)
    if User.query.filter_by(username=username).first():
        return json_error("Username already taken.", 409)
    if User.query.filter_by(email=email).first():
        return json_error("Email already registered.", 409)

    user = User(username=username, email=email, full_name=full_name or username, email_verified=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return json_success(
        {"access_token": access_token, "refresh_token": refresh_token, "user": user.to_dict()},
        "Registration successful",
        201,
    )


@api_bp.route("/auth/login", methods=["POST"])
@limiter.limit("20 per minute")
def api_login():
    """Authenticate and return JWT tokens."""
    data = request.get_json(silent=True) or {}
    identifier = str(data.get("identifier", "")).strip()
    password = str(data.get("password", ""))

    user = User.query.filter(
        (User.email == identifier.lower()) | (User.username == identifier)
    ).first()

    if not user or not user.check_password(password):
        return json_error("Invalid credentials.", 401)

    user.last_login = datetime.utcnow()
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return json_success(
        {"access_token": access_token, "refresh_token": refresh_token, "user": user.to_dict()}
    )


@api_bp.route("/auth/refresh", methods=["POST"])
@jwt_required(refresh=True)
def api_refresh():
    """Refresh an expired access token."""
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return json_success({"access_token": access_token})


# ── User ──────────────────────────────────────────────────────────────────────

@api_bp.route("/user/me", methods=["GET"])
@jwt_required()
def api_me():
    """Return current user profile."""
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return json_error("User not found.", 404)
    return json_success(user.to_dict())


# ── Categories ────────────────────────────────────────────────────────────────

@api_bp.route("/categories", methods=["GET"])
@jwt_required()
def api_categories():
    """List all expense categories."""
    cats = Category.query.order_by(Category.name).all()
    return json_success([c.to_dict() for c in cats])


# ── Expenses ──────────────────────────────────────────────────────────────────

@api_bp.route("/expenses", methods=["GET"])
@jwt_required()
def api_expenses_list():
    """List expenses with optional filters and pagination."""
    user_id = int(get_jwt_identity())
    page = request.args.get("page", 1, type=int)
    per_page = min(100, request.args.get("per_page", 15, type=int))
    category_id = request.args.get("category", type=int)
    search = request.args.get("q", "")
    start_date = parse_date(request.args.get("start"))
    end_date = parse_date(request.args.get("end"))

    pagination = ExpenseService.get_paginated(
        user_id=user_id,
        page=page,
        per_page=per_page,
        category_id=category_id,
        search=search,
        start_date=start_date,
        end_date=end_date,
    )
    return json_success({
        "items": [e.to_dict() for e in pagination.items],
        "total": pagination.total,
        "pages": pagination.pages,
        "page": pagination.page,
    })


@api_bp.route("/expenses", methods=["POST"])
@jwt_required()
def api_expenses_create():
    """Create a new expense."""
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}

    title = sanitize_string(str(data.get("title", "")), 200)
    amount_raw = data.get("amount", 0)
    cat_id = data.get("category_id")
    date_str = data.get("date", "")
    notes = sanitize_string(str(data.get("notes", "")), 1000)
    payment = data.get("payment_method", "card")

    errors = []
    if not title:
        errors.append("title is required.")
    try:
        amount = float(amount_raw)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        errors.append("amount must be a positive number.")
        amount = 0.0
    if not cat_id or not Category.query.get(cat_id):
        errors.append("category_id is required and must be valid.")
    expense_date = parse_date(date_str)
    if not expense_date:
        errors.append("date is required (YYYY-MM-DD).")

    if errors:
        return json_error("; ".join(errors), 400)

    expense = ExpenseService.create(
        user_id=user_id,
        title=title,
        amount=amount,
        category_id=cat_id,
        expense_date=expense_date,
        notes=notes,
        payment_method=payment,
    )
    return json_success(expense.to_dict(), "Expense created", 201)


@api_bp.route("/expenses/<int:expense_id>", methods=["GET"])
@jwt_required()
def api_expense_get(expense_id: int):
    """Get a single expense."""
    user_id = int(get_jwt_identity())
    expense = ExpenseService.get_by_id(expense_id, user_id)
    if not expense:
        return json_error("Expense not found.", 404)
    return json_success(expense.to_dict())


@api_bp.route("/expenses/<int:expense_id>", methods=["PUT"])
@jwt_required()
def api_expense_update(expense_id: int):
    """Update an expense."""
    user_id = int(get_jwt_identity())
    expense = ExpenseService.get_by_id(expense_id, user_id)
    if not expense:
        return json_error("Expense not found.", 404)

    data = request.get_json(silent=True) or {}
    kwargs = {}
    if "title" in data:
        kwargs["title"] = sanitize_string(str(data["title"]), 200)
    if "amount" in data:
        kwargs["amount"] = round(float(data["amount"]), 2)
    if "category_id" in data:
        kwargs["category_id"] = data["category_id"]
    if "date" in data:
        kwargs["date"] = parse_date(data["date"])
    if "notes" in data:
        kwargs["notes"] = sanitize_string(str(data["notes"]), 1000)
    if "payment_method" in data:
        kwargs["payment_method"] = data["payment_method"]

    expense = ExpenseService.update(expense, **kwargs)
    return json_success(expense.to_dict(), "Expense updated")


@api_bp.route("/expenses/<int:expense_id>", methods=["DELETE"])
@jwt_required()
def api_expense_delete(expense_id: int):
    """Delete an expense."""
    user_id = int(get_jwt_identity())
    expense = ExpenseService.get_by_id(expense_id, user_id)
    if not expense:
        return json_error("Expense not found.", 404)
    ExpenseService.delete(expense)
    return json_success(None, "Expense deleted")


# ── Analytics ─────────────────────────────────────────────────────────────────

@api_bp.route("/analytics/dashboard", methods=["GET"])
@jwt_required()
def api_dashboard():
    """Dashboard statistics."""
    user_id = int(get_jwt_identity())
    stats = AnalyticsService.dashboard_stats(user_id)
    return json_success(stats)


@api_bp.route("/analytics/monthly", methods=["GET"])
@jwt_required()
def api_monthly():
    """Monthly spending data."""
    user_id = int(get_jwt_identity())
    year = request.args.get("year", datetime.utcnow().year, type=int)
    data = AnalyticsService.monthly_summary(user_id, year)
    return json_success(data)
