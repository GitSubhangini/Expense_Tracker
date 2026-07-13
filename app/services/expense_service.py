"""
ExpenseFlow — Expense Service
Business logic for expense CRUD, filtering, searching, and exports.
"""
import csv
import io
from datetime import datetime, date
from typing import Optional

from flask import current_app
from sqlalchemy import func, desc, asc

from app.extensions import db
from app.models.expense import Expense
from app.models.category import Category
from app.models.activity_log import ActivityLog


class ExpenseService:
    """Service layer for all expense-related operations."""

    # ── Create ────────────────────────────────────────────────────────────

    @staticmethod
    def create(
        user_id: int,
        title: str,
        amount: float,
        category_id: int,
        expense_date: date,
        notes: str = None,
        payment_method: str = "card",
        is_recurring: bool = False,
    ) -> Expense:
        """Create a new expense and log the action."""
        expense = Expense(
            user_id=user_id,
            title=title.strip(),
            amount=round(float(amount), 2),
            category_id=category_id,
            date=expense_date,
            notes=notes,
            payment_method=payment_method,
            is_recurring=is_recurring,
        )
        db.session.add(expense)
        db.session.flush()  # get the ID before commit

        # Audit log
        log = ActivityLog(
            user_id=user_id,
            action="expense.create",
            description=f"Added expense '{title}' — ${amount:.2f}",
        )
        db.session.add(log)
        db.session.commit()
        return expense

    # ── Read / Query ──────────────────────────────────────────────────────

    @staticmethod
    def get_by_id(expense_id: int, user_id: int) -> Optional[Expense]:
        """Fetch an expense ensuring it belongs to the user."""
        return Expense.query.filter_by(id=expense_id, user_id=user_id).first()

    @staticmethod
    def get_paginated(
        user_id: int,
        page: int = 1,
        per_page: int = None,
        category_id: int = None,
        search: str = None,
        start_date: date = None,
        end_date: date = None,
        sort_by: str = "date",
        sort_dir: str = "desc",
        payment_method: str = None,
    ):
        """
        Return a paginated query of the user's expenses with optional filters.
        Returns a Flask-SQLAlchemy Pagination object.
        """
        if per_page is None:
            per_page = current_app.config.get("EXPENSES_PER_PAGE", 15)

        query = Expense.query.filter_by(user_id=user_id)

        # Filters
        if category_id:
            query = query.filter(Expense.category_id == category_id)
        if search:
            query = query.filter(Expense.title.ilike(f"%{search}%"))
        if start_date:
            query = query.filter(Expense.date >= start_date)
        if end_date:
            query = query.filter(Expense.date <= end_date)
        if payment_method:
            query = query.filter(Expense.payment_method == payment_method)

        # Sorting
        sort_col = {
            "date": Expense.date,
            "amount": Expense.amount,
            "title": Expense.title,
            "created_at": Expense.created_at,
        }.get(sort_by, Expense.date)

        order_fn = desc if sort_dir == "desc" else asc
        query = query.order_by(order_fn(sort_col))

        return query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_recent(user_id: int, limit: int = 5) -> list[Expense]:
        """Return the N most recent expenses."""
        return (
            Expense.query.filter_by(user_id=user_id)
            .order_by(desc(Expense.date), desc(Expense.created_at))
            .limit(limit)
            .all()
        )

    # ── Update ────────────────────────────────────────────────────────────

    @staticmethod
    def update(expense: Expense, **kwargs) -> Expense:
        """Update expense fields and log the action."""
        for key, value in kwargs.items():
            if hasattr(expense, key) and value is not None:
                setattr(expense, key, value)

        log = ActivityLog(
            user_id=expense.user_id,
            action="expense.update",
            description=f"Updated expense '{expense.title}'",
        )
        db.session.add(log)
        db.session.commit()
        return expense

    # ── Delete ────────────────────────────────────────────────────────────

    @staticmethod
    def delete(expense: Expense) -> None:
        """Soft-delete (hard delete here; extend with soft delete if needed)."""
        log = ActivityLog(
            user_id=expense.user_id,
            action="expense.delete",
            description=f"Deleted expense '{expense.title}' — ${expense.amount:.2f}",
        )
        db.session.add(log)
        db.session.delete(expense)
        db.session.commit()

    # ── Aggregates ────────────────────────────────────────────────────────

    @staticmethod
    def total_for_month(user_id: int, year: int, month: int) -> float:
        """Return total spending for a given month."""
        result = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            func.extract("year", Expense.date) == year,
            func.extract("month", Expense.date) == month,
        ).scalar()
        return float(result or 0)

    @staticmethod
    def total_for_user(user_id: int) -> float:
        """Return lifetime total spending."""
        result = db.session.query(func.sum(Expense.amount)).filter_by(
            user_id=user_id
        ).scalar()
        return float(result or 0)

    # ── Export ────────────────────────────────────────────────────────────

    @staticmethod
    def export_csv(user_id: int) -> str:
        """Export all user expenses as a CSV string."""
        expenses = (
            Expense.query.filter_by(user_id=user_id)
            .order_by(desc(Expense.date))
            .all()
        )
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["ID", "Title", "Amount", "Category", "Date", "Payment Method", "Notes", "Created At"]
        )
        for e in expenses:
            writer.writerow([
                e.id,
                e.title,
                f"{float(e.amount):.2f}",
                e.category.name if e.category else "",
                e.date.isoformat() if e.date else "",
                e.payment_method or "",
                e.notes or "",
                e.created_at.isoformat() if e.created_at else "",
            ])
        return output.getvalue()
