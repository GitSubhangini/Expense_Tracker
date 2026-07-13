"""
ExpenseFlow — Application Entry Point
"""
import os
from app import create_app
from app.extensions import db
from app.models.category import Category

app = create_app()


@app.shell_context_processor
def make_shell_context():
    """Flask shell context for debugging."""
    return {"db": db, "app": app}


@app.cli.command("seed-categories")
def seed_categories():
    """Seed default expense categories."""
    with app.app_context():
        defaults = [
            {"name": "Food & Dining",     "icon": "🍔", "color": "#f97316"},
            {"name": "Travel",            "icon": "✈️",  "color": "#3b82f6"},
            {"name": "Shopping",          "icon": "🛍️",  "color": "#a855f7"},
            {"name": "Bills & Utilities", "icon": "🧾", "color": "#ef4444"},
            {"name": "Entertainment",     "icon": "🎬", "color": "#ec4899"},
            {"name": "Health & Fitness",  "icon": "💪", "color": "#10b981"},
            {"name": "Education",         "icon": "📚", "color": "#6366f1"},
            {"name": "Others",            "icon": "📦", "color": "#6b7280"},
        ]
        for cat in defaults:
            existing = Category.query.filter_by(name=cat["name"]).first()
            if not existing:
                db.session.add(Category(**cat))
        db.session.commit()
        print("✅ Default categories seeded.")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
