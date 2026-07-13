"""ExpenseFlow — Main Routes (landing page, dashboard)"""
from datetime import datetime
from flask import render_template, redirect, url_for
from flask_login import login_required, current_user

from app.main import main_bp
from app.services.expense_service import ExpenseService
from app.services.analytics_service import AnalyticsService
from app.models.category import Category


@main_bp.route("/")
def landing():
    """Public landing page."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("landing.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Main user dashboard."""
    now = datetime.utcnow()
    stats = AnalyticsService.dashboard_stats(current_user.id)
    recent = ExpenseService.get_recent(current_user.id, limit=6)
    monthly = AnalyticsService.monthly_summary(current_user.id, now.year)
    category_data = AnalyticsService.category_breakdown(
        current_user.id, now.year, now.month
    )

    # Budget progress
    budget = float(current_user.monthly_budget or 0)
    budget_used = stats["this_month"]
    budget_pct = min(100, round(budget_used / budget * 100) if budget > 0 else 0)

    return render_template(
        "dashboard/index.html",
        stats=stats,
        recent=recent,
        monthly=monthly,
        category_data=category_data,
        budget=budget,
        budget_used=budget_used,
        budget_pct=budget_pct,
        now=now,
    )
