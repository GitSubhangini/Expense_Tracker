"""
ExpenseFlow — Budget Service
Business logic for budget CRUD and usage calculations.
"""
from datetime import datetime
from sqlalchemy import func
from app.extensions import db
from app.models.budget import Budget
from app.models.expense import Expense
from app.models.category import Category


class BudgetService:

    @staticmethod
    def get_month_budgets(user_id: int, year: int, month: int) -> list[dict]:
        """Return all budgets for a month with actual spending and progress."""
        budgets = Budget.query.filter_by(user_id=user_id, year=year, month=month).all()
        result = []
        for b in budgets:
            spent = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                Expense.category_id == b.category_id,
                func.extract("year",  Expense.date) == year,
                func.extract("month", Expense.date) == month,
            ).scalar() or 0
            spent = float(spent)
            limit = float(b.amount)
            pct   = min(100, round(spent / limit * 100) if limit > 0 else 0)
            result.append({
                "id":       b.id,
                "category": b.category.to_dict() if b.category else {},
                "limit":    limit,
                "spent":    spent,
                "remaining": max(0, limit - spent),
                "pct":      pct,
                "status":   "danger" if pct >= 90 else "warning" if pct >= 70 else "success",
            })
        return sorted(result, key=lambda x: x["pct"], reverse=True)

    @staticmethod
    def upsert(user_id: int, category_id: int, amount: float, year: int, month: int) -> Budget:
        """Create or update a budget."""
        b = Budget.query.filter_by(
            user_id=user_id, category_id=category_id, year=year, month=month
        ).first()
        if b:
            b.amount = round(amount, 2)
        else:
            b = Budget(
                user_id=user_id, category_id=category_id,
                amount=round(amount, 2), year=year, month=month,
            )
            db.session.add(b)
        db.session.commit()
        return b

    @staticmethod
    def delete(budget_id: int, user_id: int) -> bool:
        b = Budget.query.filter_by(id=budget_id, user_id=user_id).first()
        if b:
            db.session.delete(b)
            db.session.commit()
            return True
        return False

    @staticmethod
    def total_budget_usage(user_id: int, year: int, month: int) -> dict:
        """Overall budget utilisation across all categories."""
        total_budget = db.session.query(func.sum(Budget.amount)).filter_by(
            user_id=user_id, year=year, month=month
        ).scalar() or 0
        total_spent = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            func.extract("year",  Expense.date) == year,
            func.extract("month", Expense.date) == month,
        ).scalar() or 0
        total_budget = float(total_budget)
        total_spent  = float(total_spent)
        pct = min(100, round(total_spent / total_budget * 100) if total_budget > 0 else 0)
        return {
            "total_budget": total_budget,
            "total_spent":  total_spent,
            "remaining":    max(0, total_budget - total_spent),
            "pct":          pct,
        }
