from datetime import datetime, timedelta, timezone
from pathlib import Path

import click
from flask import Flask, jsonify, render_template, request
from flask_wtf.csrf import CSRFError, CSRFProtect

from ai.ml.predict import ModelUnavailable, load_model
from app.config import ROOT, settings
from app.database import close_db, init_db

csrf = CSRFProtect()
WIB = timezone(timedelta(hours=7))


def format_wib(value: str | None) -> str:
    """Konversi timestamp ISO UTC dari database ke format tampilan WIB (UTC+7)."""
    if not value:
        return "-"
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")
    except ValueError:
        return value


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder=str(ROOT / "app/templates"),
        static_folder=str(ROOT / "app/static"),
        static_url_path="/static",
        instance_path=str(ROOT / "instance"),
    )
    app.config.from_mapping(settings(load_env=test_config is None))
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Jalankan python run.py --setup atau isi MINDLY_SECRET_KEY.")
    Path(app.instance_path).mkdir(exist_ok=True)
    csrf.init_app(app)
    app.teardown_appcontext(close_db)
    app.jinja_env.filters["wib"] = format_wib

    # Serving never trains. Successful artifacts are cached once per process/path.
    try:
        load_model(Path(app.config["MODEL_DIR"]).resolve())
    except ModelUnavailable:
        pass  # Missing model keeps public pages available; screening returns 503.

    from app.routes import auth, chatbot, counselor, pages, screening

    for module in (pages, screening, auth, counselor, chatbot):
        app.register_blueprint(module.bp)

    @app.cli.command("init-db")
    def init_db_command():
        """Create missing database tables without deleting existing records."""
        init_db()
        click.echo("Database siap.")

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
        )
        return response

    def error_response(message, status):
        if request.is_json:
            return jsonify(success=False, error=message), status
        return render_template("error.html", message=message, status=status), status

    @app.errorhandler(CSRFError)
    def invalid_csrf(error):
        return error_response("Token CSRF tidak valid. Muat ulang formulir.", 400)

    @app.errorhandler(ModelUnavailable)
    def missing_model(error):
        return error_response("Model belum tersedia atau tidak cocok. Coba lagi nanti.", 503)

    @app.errorhandler(400)
    @app.errorhandler(401)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(413)
    def http_error(error):
        return error_response(error.description, error.code)

    return app
