"""
ExpenseFlow — AI Insights Service
Rule-based financial intelligence engine that generates:
 - Financial health score (0-100)
 - Spending pattern analysis
 - Smart budget recommendations
 - Personalized savings tips
 - Overspending alerts
"""
from datetime import datetime, date
from collections import defaultdict

from sqlalchemy import func

from app.extensions import db
from app.models.expense import Expense
from app.models.budget import Budget
from app.models.category import Category


class AIInsightsService:
    """AI-powered financial insights engine."""

    # ── Financial Health Score ────────────────────────────────────────
    @staticmethod
    def health_score(user_id: int) -> dict:
        """
        Compute a 0-100 financial health score based on:
        - Budget adherence (40 pts)
        - Spending consistency (20 pts)
        - Category diversity (20 pts)
        - Savings rate (20 pts)
        """
        now = datetime.utcnow()
        y, m = now.year, now.month

        score = 0
        breakdown = {}

        # ── 1. Budget adherence (40 pts) ──
        total_budget = db.session.query(func.sum(Budget.amount)).filter(
            Budget.user_id == user_id, Budget.year == y, Budget.month == m
        ).scalar() or 0

        total_spent = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            func.extract("year",  Expense.date) == y,
            func.extract("month", Expense.date) == m,
        ).scalar() or 0

        if total_budget > 0:
            ratio = float(total_spent) / float(total_budget)
            budget_pts = max(0, int(40 * (1 - max(0, ratio - 1))))
        else:
            budget_pts = 20  # neutral if no budget set
        score += budget_pts
        breakdown["budget_adherence"] = budget_pts

        # ── 2. Spending consistency (20 pts) ──
        monthly_totals = []
        cur_y, cur_m = y, m
        for _ in range(3):
            t = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                func.extract("year",  Expense.date) == cur_y,
                func.extract("month", Expense.date) == cur_m,
            ).scalar() or 0
            monthly_totals.append(float(t))
            cur_m -= 1
            if cur_m == 0:
                cur_m = 12
                cur_y -= 1

        if len(set(monthly_totals)) <= 1 or max(monthly_totals) == 0:
            consistency_pts = 20
        else:
            avg = sum(monthly_totals) / len(monthly_totals)
            variance_ratio = (max(monthly_totals) - min(monthly_totals)) / (avg + 1)
            consistency_pts = max(0, int(20 - variance_ratio * 10))
        score += consistency_pts
        breakdown["consistency"] = consistency_pts

        # ── 3. Category diversity (20 pts) ──
        cat_count = db.session.query(func.count(func.distinct(Expense.category_id))).filter(
            Expense.user_id == user_id,
            func.extract("year",  Expense.date) == y,
            func.extract("month", Expense.date) == m,
        ).scalar() or 0
        diversity_pts = min(20, cat_count * 3)
        score += diversity_pts
        breakdown["diversity"] = diversity_pts

        # ── 4. Savings rate (20 pts) ──
        prev_m, prev_y = (m - 1 or 12), (y if m > 1 else y - 1)
        prev_spent = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            func.extract("year",  Expense.date) == prev_y,
            func.extract("month", Expense.date) == prev_m,
        ).scalar() or 0

        if float(prev_spent) > 0:
            change = (float(total_spent) - float(prev_spent)) / float(prev_spent)
            savings_pts = max(0, int(20 * (1 - max(0, change))))
        else:
            savings_pts = 10
        score += savings_pts
        breakdown["savings_trend"] = savings_pts

        score = min(100, score)

        # Grade label
        if score >= 85:
            grade, label, color = "A", "Excellent", "#10b981"
        elif score >= 70:
            grade, label, color = "B", "Good",      "#6366f1"
        elif score >= 55:
            grade, label, color = "C", "Fair",      "#f59e0b"
        elif score >= 40:
            grade, label, color = "D", "Needs Work", "#f97316"
        else:
            grade, label, color = "F", "Critical",  "#ef4444"

        return {
            "score":     score,
            "grade":     grade,
            "label":     label,
            "color":     color,
            "breakdown": breakdown,
        }

    # ── Spending Patterns ─────────────────────────────────────────────
    @staticmethod
    def spending_patterns(user_id: int) -> list[dict]:
        """Detect notable spending patterns and return insight cards."""
        now = datetime.utcnow()
        y, m = now.year, now.month

        patterns = []

        # Pattern 1 — biggest category this month
        rows = (
            db.session.query(
                Category.name, Category.icon, Category.color,
                func.sum(Expense.amount).label("total"),
            )
            .join(Expense, Expense.category_id == Category.id)
            .filter(
                Expense.user_id == user_id,
                func.extract("year",  Expense.date) == y,
                func.extract("month", Expense.date) == m,
            )
            .group_by(Category.id)
            .order_by(func.sum(Expense.amount).desc())
            .limit(3)
            .all()
        )
        if rows:
            top = rows[0]
            patterns.append({
                "type":    "top_category",
                "icon":    top.icon,
                "title":   f"Highest spend: {top.name}",
                "message": f"You spent the most on {top.name} this month "
                           f"(${float(top.total):,.2f}). Consider reviewing this category.",
                "color":   top.color,
                "severity": "info",
            })

        # Pattern 2 — month-over-month change
        prev_m, prev_y = (m - 1 or 12), (y if m > 1 else y - 1)
        this_total = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            func.extract("year",  Expense.date) == y,
            func.extract("month", Expense.date) == m,
        ).scalar() or 0
        prev_total = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            func.extract("year",  Expense.date) == prev_y,
            func.extract("month", Expense.date) == prev_m,
        ).scalar() or 0

        if float(prev_total) > 0:
            pct = (float(this_total) - float(prev_total)) / float(prev_total) * 100
            if pct > 20:
                patterns.append({
                    "type":    "spending_spike",
                    "icon":    "📈",
                    "title":   f"Spending up {pct:.0f}% vs last month",
                    "message": "Your spending has increased significantly. Review your largest expenses.",
                    "color":   "#ef4444",
                    "severity": "warning",
                })
            elif pct < -15:
                patterns.append({
                    "type":    "spending_drop",
                    "icon":    "📉",
                    "title":   f"Great job! Spending down {abs(pct):.0f}%",
                    "message": "You've reduced spending compared to last month. Keep it up!",
                    "color":   "#10b981",
                    "severity": "success",
                })

        # Pattern 3 — budget overspend check
        budgets = Budget.query.filter_by(user_id=user_id, year=y, month=m).all()
        for b in budgets:
            spent = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                Expense.category_id == b.category_id,
                func.extract("year",  Expense.date) == y,
                func.extract("month", Expense.date) == m,
            ).scalar() or 0
            pct_used = float(spent) / float(b.amount) * 100 if float(b.amount) > 0 else 0
            if pct_used >= 90:
                cat = db.session.get(Category, b.category_id)
                cat_name = cat.name if cat else "Unknown"
                patterns.append({
                    "type":    "budget_alert",
                    "icon":    "⚠️",
                    "title":   f"Budget alert: {cat_name}",
                    "message": f"You've used {pct_used:.0f}% of your {cat_name} budget. "
                               f"Only ${float(b.amount) - float(spent):,.2f} remaining.",
                    "color":   "#f59e0b",
                    "severity": "warning",
                })

        return patterns[:5]  # cap at 5 cards

    # ── Smart Tips ────────────────────────────────────────────────────
    @staticmethod
    def savings_tips(user_id: int) -> list[dict]:
        """Generate personalised savings tips based on spending data."""
        now = datetime.utcnow()
        y, m = now.year, now.month

        # Get category breakdown
        rows = (
            db.session.query(
                Category.name,
                func.sum(Expense.amount).label("total"),
            )
            .join(Expense, Expense.category_id == Category.id)
            .filter(
                Expense.user_id == user_id,
                func.extract("year",  Expense.date) == y,
                func.extract("month", Expense.date) == m,
            )
            .group_by(Category.name)
            .order_by(func.sum(Expense.amount).desc())
            .all()
        )
        cat_map = {r.name: float(r.total) for r in rows}

        tips = []

        if cat_map.get("Food & Dining", 0) > 300:
            tips.append({
                "icon": "🍱",
                "title": "Meal Prep Savings",
                "tip": "Your food spending is high. Meal prepping on weekends could save you up to 40%.",
            })
        if cat_map.get("Entertainment", 0) > 150:
            tips.append({
                "icon": "🎬",
                "title": "Entertainment Audit",
                "tip": "Consider auditing your streaming subscriptions — most people pay for 3+ they rarely use.",
            })
        if cat_map.get("Shopping", 0) > 400:
            tips.append({
                "icon": "🛍️",
                "title": "48-Hour Rule",
                "tip": "Try the 48-hour rule: wait 2 days before any non-essential purchase to reduce impulse buying.",
            })
        if cat_map.get("Travel", 0) > 200:
            tips.append({
                "icon": "✈️",
                "title": "Travel Rewards",
                "tip": "Sign up for a travel credit card to earn points on your travel spending and reduce future costs.",
            })

        # Generic tips to fill gaps
        generic = [
            {"icon": "💰", "title": "50/30/20 Rule",
             "tip": "Budget 50% for needs, 30% for wants, 20% for savings and debt repayment."},
            {"icon": "📊", "title": "Track Weekly",
             "tip": "People who review expenses weekly save 15% more than those who review monthly."},
            {"icon": "🎯", "title": "Set Mini Goals",
             "tip": "Break your savings goal into monthly targets. Small wins build momentum."},
            {"icon": "🔄", "title": "Automate Savings",
             "tip": "Set up an automatic transfer on payday — save before you spend."},
        ]
        for g in generic:
            if len(tips) >= 4:
                break
            tips.append(g)

        return tips[:4]

    # ── Budget Recommendations ────────────────────────────────────────
    @staticmethod
    def budget_recommendations(user_id: int) -> list[dict]:
        """Recommend budget amounts based on 3-month averages."""
        now = datetime.utcnow()
        y, m = now.year, now.month

        # 3-month average per category
        results = []
        categories = Category.query.all()
        for cat in categories:
            totals = []
            cy, cm = y, m
            for _ in range(3):
                t = db.session.query(func.sum(Expense.amount)).filter(
                    Expense.user_id == user_id,
                    Expense.category_id == cat.id,
                    func.extract("year",  Expense.date) == cy,
                    func.extract("month", Expense.date) == cm,
                ).scalar() or 0
                totals.append(float(t))
                cm -= 1
                if cm == 0:
                    cm = 12
                    cy -= 1

            avg = sum(totals) / len(totals) if totals else 0
            if avg > 0:
                # Recommend 10% less than average as a stretch goal
                recommended = round(avg * 0.9, 2)
                existing = Budget.query.filter_by(
                    user_id=user_id, category_id=cat.id, year=y, month=m
                ).first()
                results.append({
                    "category_id":   cat.id,
                    "category_name": cat.name,
                    "category_icon": cat.icon,
                    "category_color": cat.color,
                    "avg_3m":         round(avg, 2),
                    "recommended":    recommended,
                    "current_budget": float(existing.amount) if existing else None,
                })

        results.sort(key=lambda x: x["avg_3m"], reverse=True)
        return results[:5]
