"""
ExpenseFlow — Reports Routes
"""
from datetime import datetime
from flask import render_template, request, make_response, flash, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import desc

from app.reports import reports_bp
from app.models.expense import Expense
from app.services.report_service import ReportService
from app.utils.helpers import parse_date


def _filtered_expenses(user_id, start=None, end=None, category_id=None):
    q = Expense.query.filter_by(user_id=user_id)
    if start:
        q = q.filter(Expense.date >= start)
    if end:
        q = q.filter(Expense.date <= end)
    if category_id:
        q = q.filter(Expense.category_id == category_id)
    return q.order_by(desc(Expense.date)).all()


@reports_bp.route("/")
@login_required
def index():
    from app.models.category import Category
    now        = datetime.utcnow()
    categories = Category.query.order_by(Category.name).all()
    return render_template("reports/index.html", categories=categories, now=now)


@reports_bp.route("/download/pdf")
@login_required
def download_pdf():
    start      = parse_date(request.args.get("start"))
    end        = parse_date(request.args.get("end"))
    cat_id     = request.args.get("category", type=int)
    expenses   = _filtered_expenses(current_user.id, start, end, cat_id)

    if not expenses:
        flash("No expenses found for the selected filters.", "warning")
        return redirect(url_for("reports.index"))

    pdf_bytes  = ReportService.generate_pdf(current_user, expenses)
    fname      = f"report_{current_user.username}_{now_str()}.pdf"
    response   = make_response(pdf_bytes)
    response.headers["Content-Type"]        = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename={fname}"
    return response


@reports_bp.route("/download/csv")
@login_required
def download_csv():
    start    = parse_date(request.args.get("start"))
    end      = parse_date(request.args.get("end"))
    cat_id   = request.args.get("category", type=int)
    expenses = _filtered_expenses(current_user.id, start, end, cat_id)

    if not expenses:
        flash("No expenses found for the selected filters.", "warning")
        return redirect(url_for("reports.index"))

    csv_data = ReportService.generate_csv(expenses)
    fname    = f"expenses_{current_user.username}_{now_str()}.csv"
    response = make_response(csv_data)
    response.headers["Content-Type"]        = "text/csv"
    response.headers["Content-Disposition"] = f"attachment; filename={fname}"
    return response


def now_str():
    return datetime.utcnow().strftime("%Y%m%d_%H%M")
