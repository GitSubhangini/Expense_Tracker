"""
ExpenseFlow — Application Factory
"""
import os
import logging
from logging.handlers import RotatingFileHandler

from flask import Flask, render_template

from app.config.config import config_map
from app.extensions import db, migrate, login_manager, bcrypt, jwt, csrf, limiter


def create_app(config_name: str = None) -> Flask:
    """
    Application factory — creates and configures the Flask app.

    Args:
        config_name: One of 'development', 'production', 'testing'.
                     Falls back to FLASK_ENV env var, then 'development'.
    """
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    # ── Load configuration ──────────────────────────────────────────────
    env = config_name or os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_map.get(env, config_map["development"]))

    # ── Ensure upload folder exists ──────────────────────────────────────
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ── Initialize extensions ────────────────────────────────────────────
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # ── Register blueprints ──────────────────────────────────────────────
    from app.auth          import auth_bp
    from app.expenses      import expenses_bp
    from app.analytics     import analytics_bp
    from app.profile       import profile_bp
    from app.api           import api_bp
    from app.main          import main_bp
    from app.budgets       import budgets_bp
    from app.notifications import notifications_bp
    from app.admin         import admin_bp
    from app.reports       import reports_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp,          url_prefix="/auth")
    app.register_blueprint(expenses_bp,      url_prefix="/expenses")
    app.register_blueprint(analytics_bp,     url_prefix="/analytics")
    app.register_blueprint(profile_bp,       url_prefix="/profile")
    app.register_blueprint(api_bp,           url_prefix="/api/v1")
    app.register_blueprint(budgets_bp,       url_prefix="/budgets")
    app.register_blueprint(notifications_bp, url_prefix="/notifications")
    app.register_blueprint(admin_bp,         url_prefix="/admin")
    app.register_blueprint(reports_bp,       url_prefix="/reports")

    # ── User loader for Flask-Login ──────────────────────────────────────
    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    # ── Error handlers ───────────────────────────────────────────────────
    _register_error_handlers(app)

    # ── Logging ──────────────────────────────────────────────────────────
    _configure_logging(app)

    # ── Jinja2 globals ───────────────────────────────────────────────────
    _register_template_globals(app)

    return app


def _register_error_handlers(app: Flask) -> None:
    """Register custom HTTP error handlers."""

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403


def _configure_logging(app: Flask) -> None:
    """Set up rotating file logging for production."""
    if not app.debug and not app.testing:
        logs_dir = "logs"
        os.makedirs(logs_dir, exist_ok=True)
        handler = RotatingFileHandler(
            os.path.join(logs_dir, "expenseflow.log"),
            maxBytes=1_000_000,
            backupCount=5,
        )
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
        )
        handler.setFormatter(formatter)
        app.logger.addHandler(handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info("ExpenseFlow startup")


def _register_template_globals(app: Flask) -> None:
    """Inject global variables/functions into Jinja2 templates."""
    from datetime import datetime
    from flask_login import current_user

    @app.template_global()
    def current_year():
        return datetime.utcnow().year

    @app.template_global()
    def unread_notifications():
        """Return unread notification count for the topbar bell."""
        try:
            if current_user.is_authenticated:
                from app.services.notification_service import NotificationService
                return NotificationService.unread_count(current_user.id)
        except Exception:
            pass
        return 0

    @app.template_filter("currency")
    def currency_filter(value, symbol="$"):
        try:
            return f"{symbol}{float(value):,.2f}"
        except (ValueError, TypeError):
            return f"{symbol}0.00"

    @app.template_filter("short_date")
    def short_date_filter(value):
        if value is None:
            return ""
        return value.strftime("%b %d, %Y")
