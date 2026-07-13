"""
ExpenseFlow — User Service
"""
import os
from werkzeug.utils import secure_filename
from flask import current_app
from app.extensions import db
from app.models.user import User


class UserService:
    """Service layer for user profile and settings operations."""

    @staticmethod
    def update_profile(user: User, **kwargs) -> User:
        """Update user profile fields."""
        allowed = {"full_name", "bio", "currency", "currency_symbol", "monthly_budget"}
        for key, value in kwargs.items():
            if key in allowed and value is not None:
                setattr(user, key, value)
        db.session.commit()
        return user

    @staticmethod
    def change_password(user: User, new_password: str) -> bool:
        """Hash and store a new password."""
        user.set_password(new_password)
        db.session.commit()
        return True

    @staticmethod
    def save_avatar(user: User, file) -> str:
        """Save uploaded avatar and return relative URL."""
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        allowed = current_app.config["ALLOWED_EXTENSIONS"]

        ext = file.filename.rsplit(".", 1)[-1].lower()
        if ext not in allowed:
            raise ValueError("Invalid file type")

        filename = secure_filename(f"avatar_{user.id}.{ext}")
        save_path = os.path.join(upload_folder, filename)
        file.save(save_path)

        url = f"/static/uploads/{filename}"
        user.avatar_url = url
        db.session.commit()
        return url

    @staticmethod
    def update_theme(user: User, theme: str) -> User:
        """Persist theme preference to the database."""
        if theme in ("light", "dark"):
            user.theme = theme
            db.session.commit()
        return user
