"""
ExpenseFlow — Marshmallow Validation Schemas
Used by the REST API layer for input validation and serialization.
"""
from marshmallow import Schema, fields, validate, validates, ValidationError, post_load
from datetime import date


# ── Expense Schemas ───────────────────────────────────────────────

class ExpenseCreateSchema(Schema):
    title          = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    amount         = fields.Float(required=True, validate=validate.Range(min=0.01, max=9_999_999))
    category_id    = fields.Int(required=True)
    date           = fields.Date(required=True)
    notes          = fields.Str(load_default=None, validate=validate.Length(max=1000))
    payment_method = fields.Str(
        load_default="card",
        validate=validate.OneOf(["cash", "card", "online", "upi", "other"]),
    )
    is_recurring   = fields.Bool(load_default=False)


class ExpenseUpdateSchema(Schema):
    title          = fields.Str(validate=validate.Length(min=1, max=200))
    amount         = fields.Float(validate=validate.Range(min=0.01))
    category_id    = fields.Int()
    date           = fields.Date()
    notes          = fields.Str(validate=validate.Length(max=1000))
    payment_method = fields.Str(
        validate=validate.OneOf(["cash", "card", "online", "upi", "other"])
    )


# ── Auth Schemas ──────────────────────────────────────────────────

class RegisterSchema(Schema):
    username = fields.Str(
        required=True,
        validate=[validate.Length(min=3, max=80), validate.Regexp(r"^[a-zA-Z0-9_]+$",
                  error="Username may only contain letters, numbers, and underscores.")],
    )
    email    = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=8, max=128))
    full_name = fields.Str(load_default=None, validate=validate.Length(max=100))


class LoginSchema(Schema):
    identifier = fields.Str(required=True)
    password   = fields.Str(required=True)


# ── Budget Schema ─────────────────────────────────────────────────

class BudgetSchema(Schema):
    category_id = fields.Int(required=True)
    amount      = fields.Float(required=True, validate=validate.Range(min=1))
    month       = fields.Int(required=True, validate=validate.Range(min=1, max=12))
    year        = fields.Int(required=True, validate=validate.Range(min=2000, max=2100))


# ── Singleton instances ───────────────────────────────────────────
expense_create_schema  = ExpenseCreateSchema()
expense_update_schema  = ExpenseUpdateSchema()
register_schema        = RegisterSchema()
login_schema           = LoginSchema()
budget_schema          = BudgetSchema()
