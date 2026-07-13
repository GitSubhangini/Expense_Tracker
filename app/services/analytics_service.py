"""
ExpenseFlow — Analytics Service
Aggregates and chart-ready data for the analytics dashboard.
"""
from datetime import datetime, date
from calendar import month_name
from collections import defaultdict

from sqlalchemy import func, desc

from app.extensions import db
from app.models.expense import Expense
from app.models.category import Category


class AnalyticsService:
    """Service layer for analytics computations."""

    @staticmethod
    def monthly_summary(user_id: int, year: int) -> list[dict]:
        """
        Monthly totals for a full year.
        Returns list of {month, month_name, total} dicts.
        """
        rows = (
            db.session.query(
                func.extract("month", Expense.date).label("month"),
                func.sum(Expense.amount).label("total"),
            )
            .filter(
                Expense.user_id == user_id,
                func.extract("year", Expense.date) == year,
            )
            .group_by("month")
            .all()
        )
        # Build a full 12-month structure
        totals = {int(r.month): float(r.total) for r in rows}
        return [
            {
                "month": m,
                "month_name": month_name[m][:3],
                "total": totals.get(m, 0.0),
            }
            for m in range(1, 13)
        ]

    @staticmethod
    def category_breakdown(user_id: int, year: int, month: int) -> list[dict]:
        """
        Spending per category for a given month.
        Returns list of {category_id, name, icon, color, total, percentage}.
        """
        rows = (
            db.session.query(
                Category.id,
                Category.name,
                Category.icon,
                Category.color,
                func.sum(Expense.amount).label("total"),
            )
            .join(Expense, Expense.category_id == Category.id)
            .filter(
                Expense.user_id == user_id,
                func.extract("year", Expense.date) == year,
                func.extract("month", Expense.date) == month,
            )
            .group_by(Category.id, Category.name, Category.icon, Category.color)
            .order_by(desc("total"))
            .all()
        )
        grand_total = sum(float(r.total) for r in rows) or 1
        return [
            {
                "category_id": r.id,
                "name": r.name,
                "icon": r.icon,
                "color": r.color,
                "total": float(r.total),
                "percentage": round(float(r.total) / grand_total * 100, 1),
            }
            for r in rows
        ]

    @staticmethod
    def weekly_spending(user_id: int, year: int, month: int) -> list[dict]:
        """
        Daily spending for a month, grouped into weeks.
        Returns list of {week, total}.
        """
        rows = (
            db.session.query(
                func.extract("day", Expense.date).label("day"),
                func.sum(Expense.amount).label("total"),
            )
            .filter(
                Expense.user_id == user_id,
                func.extract("year", Expense.date) == year,
                func.extract("month", Expense.date) == month,
            )
            .group_by("day")
            .all()
        )
        weeks: dict[int, float] = defaultdict(float)
        for r in rows:
            week_num = (int(r.day) - 1) // 7 + 1
            weeks[week_num] += float(r.total)
        return [{"week": f"Week {w}", "total": t} for w, t in sorted(weeks.items())]

    @staticmethod
    def top_category(user_id: int, year: int, month: int) -> dict | None:
        """Return the category with the highest spend this month."""
        breakdown = AnalyticsService.category_breakdown(user_id, year, month)
        return breakdown[0] if breakdown else None

    @staticmethod
    def spending_trend(user_id: int, months: int = 6) -> list[dict]:
        """
        Spending totals for the last N months (for trend line chart).
        Returns list of {label, total}.
        """
        from dateutil.relativedelta import relativedelta  # optional dep
        today = datetime.utcnow()
        results = []
        for i in range(months - 1, -1, -1):
            target = today - relativedelta(months=i)  # type: ignore[operator]
            y, m = target.year, target.month
            total_q = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                func.extract("year", Expense.date) == y,
                func.extract("month", Expense.date) == m,
            ).scalar()
            results.append({
                "label": target.strftime("%b %Y"),
                "total": float(total_q or 0),
            })
        return results

    @staticmethod
    def dashboard_stats(user_id: int) -> dict:
        """
        Aggregate dashboard KPIs.
        Returns total_all_time, this_month, last_month, this_week,
        highest_category, expense_count.
        """
        now = datetime.utcnow()
        cur_year, cur_month = now.year, now.month

        def monthly_total(year, month):
            r = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                func.extract("year", Expense.date) == year,
                func.extract("month", Expense.date) == month,
            ).scalar()
            return float(r or 0)

        # Last month
        if cur_month == 1:
            lm_year, lm_month = cur_year - 1, 12
        else:
            lm_year, lm_month = cur_year, cur_month - 1

        this_month = monthly_total(cur_year, cur_month)
        last_month = monthly_total(lm_year, lm_month)

        # This week
        week_start = now.date()
        week_start = week_start.replace(day=week_start.day - week_start.weekday())
        this_week_q = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            Expense.date >= week_start,
        ).scalar()

        total_all_time = db.session.query(func.sum(Expense.amount)).filter_by(
            user_id=user_id
        ).scalar()

        expense_count = Expense.query.filter_by(user_id=user_id).count()

        top_cat = AnalyticsService.top_category(user_id, cur_year, cur_month)

        # Month-over-month change
        if last_month > 0:
            mom_change = round((this_month - last_month) / last_month * 100, 1)
        else:
            mom_change = 0.0

        return {
            "total_all_time": float(total_all_time or 0),
            "this_month": this_month,
            "last_month": last_month,
            "this_week": float(this_week_q or 0),
            "expense_count": expense_count,
            "top_category": top_cat,
            "mom_change": mom_change,
        }
