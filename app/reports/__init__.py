"""ExpenseFlow — Reports Blueprint"""
from flask import Blueprint
reports_bp = Blueprint("reports", __name__)
from app.reports import routes  # noqa
