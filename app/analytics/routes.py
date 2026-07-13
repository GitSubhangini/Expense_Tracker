"""
ExpenseFlow — Analytics Routes
"""
from datetime import datetime
from flask import render_template, request, jsonify
from flask_login import login_required, current_user

from app.analytics import analytics_bp
from app.services.analytics_service import AnalyticsService
from app.services.ai_insights_service import AIInsightsService


@analytics_bp.route("/")
@login_required
def index():
    """Analytics dashboard with charts."""
    now = datetime.utcnow()
    year = request.args.get("year", now.year, type=int)
    month = request.args.get("month", now.month, type=int)

    monthly = AnalyticsService.monthly_summary(current_user.id, year)
    category_data = AnalyticsService.category_breakdown(current_user.id, year, month)
    weekly = AnalyticsService.weekly_spending(current_user.id, year, month)
    trend = _safe_trend(current_user.id, 6)

    return render_template(
        "analytics/index.html",
        monthly=monthly,
        category_data=category_data,
        weekly=weekly,
        trend=trend,
        selected_year=year,
        selected_month=month,
        now=now,
    )


@analytics_bp.route("/ai-insights")
@login_required
def ai_insights():
    """AI-powered financial insights page."""
    health   = AIInsightsService.health_score(current_user.id)
    patterns = AIInsightsService.spending_patterns(current_user.id)
    tips     = AIInsightsService.savings_tips(current_user.id)
    recs     = AIInsightsService.budget_recommendations(current_user.id)
    return render_template(
        "analytics/ai_insights.html",
        health=health,
        patterns=patterns,
        tips=tips,
        recs=recs,
    )


@analytics_bp.route("/api/monthly")
@login_required
def api_monthly():
    year = request.args.get("year", datetime.utcnow().year, type=int)
    data = AnalyticsService.monthly_summary(current_user.id, year)
    return jsonify(data)


@analytics_bp.route("/api/categories")
@login_required
def api_categories():
    now   = datetime.utcnow()
    year  = request.args.get("year",  now.year,  type=int)
    month = request.args.get("month", now.month, type=int)
    data  = AnalyticsService.category_breakdown(current_user.id, year, month)
    return jsonify(data)


@analytics_bp.route("/api/trend")
@login_required
def api_trend():
    data = _safe_trend(current_user.id, 6)
    return jsonify(data)


@analytics_bp.route("/api/health-score")
@login_required
def api_health_score():
    return jsonify(AIInsightsService.health_score(current_user.id))


def _safe_trend(user_id: int, months: int) -> list:
    try:
        return AnalyticsService.spending_trend(user_id, months)
    except Exception:
        from datetime import datetime
        now = datetime.utcnow()
        from app.extensions import db
        from app.models.expense import Expense
        from sqlalchemy import func
        results = []
        y, m = now.year, now.month
        for _ in range(months):
            total_q = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                func.extract("year",  Expense.date) == y,
                func.extract("month", Expense.date) == m,
            ).scalar()
            results.insert(0, {"label": f"{y}/{m:02d}", "total": float(total_q or 0)})
            m -= 1
            if m == 0:
                m = 12
                y -= 1
        return results
