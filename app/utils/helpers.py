"""
ExpenseFlow — Utility Helpers
"""
import re
from datetime import datetime, date


CURRENCY_MAP = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "INR": "₹",
    "JPY": "¥",
    "CAD": "CA$",
    "AUD": "A$",
    "CHF": "CHF",
    "CNY": "¥",
    "SGD": "S$",
}


def format_currency(amount: float, symbol: str = "$") -> str:
    """Format a float as a currency string."""
    try:
        return f"{symbol}{float(amount):,.2f}"
    except (ValueError, TypeError):
        return f"{symbol}0.00"


def parse_date(date_str: str) -> date | None:
    """Parse a date string in YYYY-MM-DD format."""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None


def sanitize_string(text: str, max_length: int = 255) -> str:
    """Strip HTML tags and limit string length."""
    if not text:
        return ""
    clean = re.sub(r"<[^>]+>", "", str(text))
    return clean[:max_length].strip()


def paginate_args(request) -> tuple[int, int]:
    """Extract page and per_page from request args with defaults."""
    try:
        page = max(1, int(request.args.get("page", 1)))
    except (ValueError, TypeError):
        page = 1
    try:
        per_page = min(100, max(5, int(request.args.get("per_page", 15))))
    except (ValueError, TypeError):
        per_page = 15
    return page, per_page


def json_success(data=None, message: str = "Success", status: int = 200) -> tuple:
    """Standard JSON success response."""
    from flask import jsonify
    return jsonify({"status": "success", "message": message, "data": data}), status


def json_error(message: str = "An error occurred", status: int = 400) -> tuple:
    """Standard JSON error response."""
    from flask import jsonify
    return jsonify({"status": "error", "message": message}), status
