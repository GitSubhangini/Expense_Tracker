"""
ExpenseFlow — Notification Service
Creates and manages in-app notifications.
"""
from datetime import datetime
from app.extensions import db
from app.models.notification import Notification


class NotificationService:

    @staticmethod
    def create(user_id: int, title: str, message: str,
               ntype: str = "info", icon: str = "🔔", link: str = None) -> Notification:
        n = Notification(
            user_id=user_id, title=title, message=message,
            type=ntype, icon=icon, link=link,
        )
        db.session.add(n)
        db.session.commit()
        return n

    @staticmethod
    def unread_count(user_id: int) -> int:
        return Notification.query.filter_by(user_id=user_id, is_read=False).count()

    @staticmethod
    def get_for_user(user_id: int, limit: int = 50):
        return (
            Notification.query.filter_by(user_id=user_id)
            .order_by(Notification.created_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def mark_read(notification_id: int, user_id: int) -> bool:
        n = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
        if n:
            n.is_read = True
            db.session.commit()
            return True
        return False

    @staticmethod
    def mark_all_read(user_id: int) -> int:
        count = Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
        db.session.commit()
        return count

    @staticmethod
    def budget_alert(user_id: int, category_name: str, pct_used: float) -> Notification:
        return NotificationService.create(
            user_id=user_id,
            title=f"Budget Alert: {category_name}",
            message=f"You've used {pct_used:.0f}% of your {category_name} budget this month.",
            ntype="warning",
            icon="⚠️",
            link="/expenses/",
        )
