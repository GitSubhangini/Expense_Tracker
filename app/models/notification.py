"""
ExpenseFlow — Notification Model
"""
from datetime import datetime
from app.extensions import db


class Notification(db.Model):
    """In-app notification for a user."""
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    title   = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type    = db.Column(
        db.Enum("info", "success", "warning", "danger", "ai"),
        default="info",
    )
    icon    = db.Column(db.String(10), default="🔔")
    is_read = db.Column(db.Boolean, default=False, index=True)
    link    = db.Column(db.String(255))            # optional deep-link
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "title":      self.title,
            "message":    self.message,
            "type":       self.type,
            "icon":       self.icon,
            "is_read":    self.is_read,
            "link":       self.link,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<Notification {self.type}: {self.title[:30]}>"
