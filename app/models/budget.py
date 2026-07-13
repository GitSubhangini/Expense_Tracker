"""
ExpenseFlow — Budget Model
"""
from datetime import datetime
from app.extensions import db


class Budget(db.Model):
    """Monthly budget limit per category for a user."""

    __tablename__ = "budgets"
    __table_args__ = (
        db.UniqueConstraint("user_id", "category_id", "month", name="uq_user_cat_month"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)

    amount = db.Column(db.Numeric(12, 2), nullable=False)
    month = db.Column(db.Integer, nullable=False)   # 1-12
    year = db.Column(db.Integer, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "amount": float(self.amount),
            "month": self.month,
            "year": self.year,
            "category": self.category.to_dict() if self.category else None,
        }

    def __repr__(self) -> str:
        return f"<Budget ${self.amount} {self.year}/{self.month}>"


class RecurringExpense(db.Model):
    """Template for automatically generated recurring expenses."""

    __tablename__ = "recurring_expenses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    title = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    frequency = db.Column(
        db.Enum("daily", "weekly", "monthly", "yearly"), default="monthly"
    )
    next_due = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Back-reference to generated expenses
    expenses = db.relationship("Expense", backref="recurring_template", lazy="dynamic")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "amount": float(self.amount),
            "frequency": self.frequency,
            "next_due": self.next_due.isoformat() if self.next_due else None,
            "is_active": self.is_active,
            "category": self.category.to_dict() if self.category else None,
        }

    def __repr__(self) -> str:
        return f"<RecurringExpense {self.title}>"
