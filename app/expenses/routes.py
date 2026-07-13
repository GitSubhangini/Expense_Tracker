"""
ExpenseFlow — Expense Routes
Full CRUD with search, filter, sort, pagination, and CSV/PDF export.
"""
import io
from datetime import datetime

from flask import (
    render_template, redirect, url_for, flash,
    request, send_file, make_response, jsonify
)
from flask_login import login_required, current_user

from app.expenses import expenses_bp
from app.services.expense_service import ExpenseService
from app.models.category import Category
from app.utils.helpers import parse_date, sanitize_string


@expenses_bp.route("/")
@login_required
def index():
    """List all expenses with filters, search, and pagination."""
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    start_date = parse_date(request.args.get("start"))
    end_date = parse_date(request.args.get("end"))
    sort_by = request.args.get("sort", "date")
    sort_dir = request.args.get("dir", "desc")
    payment = request.args.get("payment", "")

    pagination = ExpenseService.get_paginated(
        user_id=current_user.id,
        page=page,
        category_id=category_id,
        search=search,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        sort_dir=sort_dir,
        payment_method=payment or None,
    )
    categories = Category.query.order_by(Category.name).all()

    return render_template(
        "expenses/index.html",
        pagination=pagination,
        expenses=pagination.items,
        categories=categories,
        search=search,
        selected_category=category_id,
        start_date=request.args.get("start", ""),
        end_date=request.args.get("end", ""),
        sort_by=sort_by,
        sort_dir=sort_dir,
        payment=payment,
    )


@expenses_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    """Add a new expense."""
    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        title = sanitize_string(request.form.get("title", ""), 200)
        amount_raw = request.form.get("amount", "0")
        cat_id = request.form.get("category_id", type=int)
        date_raw = request.form.get("date", "")
        notes = sanitize_string(request.form.get("notes", ""), 1000)
        payment = request.form.get("payment_method", "card")
        is_recurring = bool(request.form.get("is_recurring"))

        errors = []
        if not title:
            errors.append("Title is required.")
        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            errors.append("Amount must be a positive number.")
            amount = 0.0
        if not cat_id or not Category.query.get(cat_id):
            errors.append("Please select a valid category.")
        expense_date = parse_date(date_raw)
        if not expense_date:
            errors.append("A valid date is required.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "expenses/add.html",
                categories=categories,
                form_data=request.form,
            )

        ExpenseService.create(
            user_id=current_user.id,
            title=title,
            amount=amount,
            category_id=cat_id,
            expense_date=expense_date,
            notes=notes,
            payment_method=payment,
            is_recurring=is_recurring,
        )
        flash("Expense added successfully! 💸", "success")
        return redirect(url_for("expenses.index"))

    return render_template(
        "expenses/add.html",
        categories=categories,
        today=datetime.utcnow().date().isoformat(),
    )


@expenses_bp.route("/<int:expense_id>/edit", methods=["GET", "POST"])
@login_required
def edit(expense_id: int):
    """Edit an existing expense."""
    expense = ExpenseService.get_by_id(expense_id, current_user.id)
    if not expense:
        flash("Expense not found.", "danger")
        return redirect(url_for("expenses.index"))

    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        title = sanitize_string(request.form.get("title", ""), 200)
        amount_raw = request.form.get("amount", "0")
        cat_id = request.form.get("category_id", type=int)
        date_raw = request.form.get("date", "")
        notes = sanitize_string(request.form.get("notes", ""), 1000)
        payment = request.form.get("payment_method", "card")

        errors = []
        if not title:
            errors.append("Title is required.")
        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            errors.append("Amount must be a positive number.")
            amount = 0.0
        if not cat_id or not Category.query.get(cat_id):
            errors.append("Please select a valid category.")
        expense_date = parse_date(date_raw)
        if not expense_date:
            errors.append("A valid date is required.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "expenses/edit.html",
                expense=expense,
                categories=categories,
            )

        ExpenseService.update(
            expense,
            title=title,
            amount=round(float(amount), 2),
            category_id=cat_id,
            date=expense_date,
            notes=notes,
            payment_method=payment,
        )
        flash("Expense updated successfully! ✅", "success")
        return redirect(url_for("expenses.index"))

    return render_template(
        "expenses/edit.html",
        expense=expense,
        categories=categories,
    )


@expenses_bp.route("/<int:expense_id>/delete", methods=["POST"])
@login_required
def delete(expense_id: int):
    """Delete an expense (CSRF-protected POST)."""
    expense = ExpenseService.get_by_id(expense_id, current_user.id)
    if not expense:
        flash("Expense not found.", "danger")
    else:
        ExpenseService.delete(expense)
        flash("Expense deleted.", "info")
    return redirect(url_for("expenses.index"))


@expenses_bp.route("/export/csv")
@login_required
def export_csv():
    """Download all expenses as CSV."""
    csv_data = ExpenseService.export_csv(current_user.id)
    response = make_response(csv_data)
    filename = f"expenses_{current_user.username}_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    response.headers["Content-Type"] = "text/csv"
    return response


@expenses_bp.route("/api/list")
@login_required
def api_list():
    """JSON endpoint: return filtered expenses for the Reports preview."""
    start = parse_date(request.args.get("start"))
    end   = parse_date(request.args.get("end"))
    cat_id = request.args.get("category", type=int)

    from app.models.expense import Expense
    from sqlalchemy import desc as _desc
    q = Expense.query.filter_by(user_id=current_user.id)
    if start:
        q = q.filter(Expense.date >= start)
    if end:
        q = q.filter(Expense.date <= end)
    if cat_id:
        q = q.filter(Expense.category_id == cat_id)
    expenses = q.order_by(_desc(Expense.date)).all()

    return jsonify({
        "expenses": [
            {
                "id":       e.id,
                "title":    e.title,
                "amount":   float(e.amount),
                "category": e.category.name if e.category else None,
                "date":     e.date.strftime("%b %d, %Y") if e.date else None,
                "payment":  e.payment_method or "",
            }
            for e in expenses
        ]
    })
