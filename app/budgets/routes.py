"""
ExpenseFlow — Budget Routes
"""
from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user

from app.budgets import budgets_bp
from app.services.budget_service import BudgetService
from app.services.ai_insights_service import AIInsightsService
from app.models.category import Category
from app.extensions import db


@budgets_bp.route("/")
@login_required
def index():
    now   = datetime.utcnow()
    year  = request.args.get("year",  now.year,  type=int)
    month = request.args.get("month", now.month, type=int)

    budgets      = BudgetService.get_month_budgets(current_user.id, year, month)
    usage        = BudgetService.total_budget_usage(current_user.id, year, month)
    categories   = Category.query.order_by(Category.name).all()
    recs         = AIInsightsService.budget_recommendations(current_user.id)

    return render_template(
        "budgets/index.html",
        budgets=budgets, usage=usage,
        categories=categories, recs=recs,
        selected_year=year, selected_month=month, now=now,
    )


@budgets_bp.route("/set", methods=["POST"])
@login_required
def set_budget():
    cat_id = request.form.get("category_id", type=int)
    amount = request.form.get("amount",      type=float)
    month  = request.form.get("month",       type=int)
    year   = request.form.get("year",        type=int)

    if not all([cat_id, amount, month, year]) or amount <= 0:
        flash("Please fill all fields correctly.", "danger")
        return redirect(url_for("budgets.index"))

    BudgetService.upsert(current_user.id, cat_id, amount, year, month)
    flash("Budget saved! 🎯", "success")
    return redirect(url_for("budgets.index", year=year, month=month))


@budgets_bp.route("/<int:budget_id>/delete", methods=["POST"])
@login_required
def delete_budget(budget_id: int):
    BudgetService.delete(budget_id, current_user.id)
    flash("Budget removed.", "info")
    return redirect(url_for("budgets.index"))
