"""
ExpenseFlow — Models Package
Import all models here so Flask-Migrate discovers them.
"""
from app.models.user import User
from app.models.category import Category
from app.models.budget import Budget, RecurringExpense
from app.models.expense import Expense
from app.models.activity_log import ActivityLog
from app.models.notification import Notification
from app.models.settings import UserSettings

__all__ = [
    "User", "Category", "Expense", "Budget",
    "RecurringExpense", "ActivityLog",
    "Notification", "UserSettings",
]
