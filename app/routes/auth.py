from flask import Blueprint, redirect, render_template, request, session, url_for

from app.services.counselor import (
    authenticate,
    clear_failed_attempts,
    counselor_required,
    is_rate_limited,
    record_failed_attempt,
)

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        client_key = request.remote_addr or "local"
        if is_rate_limited(client_key):
            return (
                render_template(
                    "login.html",
                    error="Terlalu banyak percobaan gagal. Coba lagi dalam 5 menit.",
                ),
                429,
            )

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if authenticate(username, password):
            clear_failed_attempts(client_key)
            session.clear()
            session["role"] = "counselor"
            session["username"] = username
            session.permanent = True
            return redirect(url_for("counselor.priority"))

        record_failed_attempt(client_key)
        return render_template("login.html", error="Kredensial tidak valid."), 401
    return render_template("login.html")


@bp.post("/logout")
@counselor_required
def logout():
    session.clear()
    return redirect(url_for("public.index"))
