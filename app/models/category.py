"""
ExpenseFlow — Category Model
"""
from app.extensions import db


class Category(db.Model):
    """Expense category (shared across all users)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    icon = db.Column(db.String(10), default="📦")
    color = db.Column(db.String(20), default="#6b7280")

    # Relationships
    expenses = db.relationship("Expense", backref="category", lazy="dynamic")
    budgets = db.relationship("Budget", backref="category", lazy="dynamic")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "icon": self.icon,
            "color": self.color,
        }

    def __repr__(self) -> str:
        return f"<Category {self.name}>"
