"""
ExpenseFlow — User Model
"""
from datetime import datetime
from flask_login import UserMixin
from app.extensions import db, bcrypt


class User(UserMixin, db.Model):
    """Registered user account."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)

    # Profile
    full_name = db.Column(db.String(100))
    avatar_url = db.Column(db.String(255))
    bio = db.Column(db.Text)

    # Settings
    currency = db.Column(db.String(10), default="USD")
    currency_symbol = db.Column(db.String(5), default="$")
    theme = db.Column(db.String(10), default="dark")
    monthly_budget = db.Column(db.Numeric(12, 2), default=0.00)

    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    email_verified = db.Column(db.Boolean, default=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    expenses = db.relationship(
        "Expense", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    budgets = db.relationship(
        "Budget", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    activity_logs = db.relationship(
        "ActivityLog", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        """Hash and store the user's password."""
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        """Verify a plaintext password against the stored hash."""
        return bcrypt.check_password_hash(self.password_hash, password)

    @property
    def display_name(self) -> str:
        """Return full name if set, else username."""
        return self.full_name or self.username

    @property
    def avatar(self) -> str:
        """Return avatar URL or a generated placeholder."""
        if self.avatar_url:
            return self.avatar_url
        initials = (self.display_name[0] if self.display_name else "U").upper()
        return f"https://ui-avatars.com/api/?name={self.display_name}&background=6366f1&color=fff&size=128"

    def to_dict(self) -> dict:
        """Serialize user to JSON-safe dict (excludes sensitive fields)."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "avatar_url": self.avatar,
            "currency": self.currency,
            "currency_symbol": self.currency_symbol,
            "monthly_budget": float(self.monthly_budget or 0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<User {self.username}>"
