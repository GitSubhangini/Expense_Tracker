"""
ExpenseFlow — Expense Model
"""
from datetime import datetime
from app.extensions import db


class Expense(db.Model):
    """Individual expense record belonging to a user."""

    __tablename__ = "expenses"
    __table_args__ = (
        db.Index("idx_expenses_user_date", "user_id", "date"),
        db.Index("idx_expenses_user_category", "user_id", "category_id"),
    )

    id = db.Column(db.Integer, primary_key=True)

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    # Core fields
    title = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    notes = db.Column(db.Text)

    # Payment method
    payment_method = db.Column(
        db.Enum("cash", "card", "online", "upi", "other"),
        default="card",
    )

    # Status for recurring expenses
    is_recurring = db.Column(db.Boolean, default=False)
    recurring_id = db.Column(
        db.Integer, db.ForeignKey("recurring_expenses.id"), nullable=True
    )

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def to_dict(self) -> dict:
        """Serialize expense to JSON-safe dict."""
        return {
            "id": self.id,
            "title": self.title,
            "amount": float(self.amount),
            "date": self.date.isoformat() if self.date else None,
            "notes": self.notes,
            "payment_method": self.payment_method,
            "is_recurring": self.is_recurring,
            "category": self.category.to_dict() if self.category else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<Expense {self.title} ${self.amount}>"
