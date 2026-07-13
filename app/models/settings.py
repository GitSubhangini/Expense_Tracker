"""
ExpenseFlow — User Settings Model
Stores per-user extended preferences.
"""
from datetime import datetime
from app.extensions import db


class UserSettings(db.Model):
    __tablename__ = "user_settings"

    id      = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
                        unique=True, nullable=False)

    # Notification preferences
    notify_budget_alert    = db.Column(db.Boolean, default=True)
    notify_weekly_summary  = db.Column(db.Boolean, default=True)
    notify_monthly_report  = db.Column(db.Boolean, default=True)
    budget_alert_threshold = db.Column(db.Integer, default=80)  # % of budget

    # Display
    date_format    = db.Column(db.String(20), default="%b %d, %Y")
    first_day_week = db.Column(db.Integer, default=1)  # 1=Monday

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "notify_budget_alert":    self.notify_budget_alert,
            "notify_weekly_summary":  self.notify_weekly_summary,
            "notify_monthly_report":  self.notify_monthly_report,
            "budget_alert_threshold": self.budget_alert_threshold,
            "date_format":            self.date_format,
            "first_day_week":         self.first_day_week,
        }

    def __repr__(self):
        return f"<UserSettings user_id={self.user_id}>"
