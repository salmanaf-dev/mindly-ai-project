from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.database import (
    class_counts,
    init_db,
    list_screening_history,
    purge_old_records,
)
from app.services.counselor import counselor_required

bp = Blueprint("counselor", __name__)


@bp.get("/prioritas")
@counselor_required
def priority():
    init_db()
    selected_category = request.args.get("category", "all")
    if selected_category not in {"all", "tinggi", "sedang", "rendah"}:
        selected_category = "all"

    selected_risk = request.args.get("risk_sort", "risk_desc")
    if selected_risk not in {"risk_desc", "risk_asc", "none"}:
        selected_risk = "risk_desc"

    selected_time = request.args.get("time_sort", "newest")
    if selected_time not in {"newest", "oldest"}:
        selected_time = "newest"

    counts = class_counts()
    rows = list_screening_history(
        category_filter=selected_category,
        risk_sort=selected_risk,
        time_sort=selected_time,
    )
    return render_template(
        "prioritas.html",
        rows=rows,
        counts=counts,
        total=sum(counts.values()),
        selected_category=selected_category,
        selected_risk=selected_risk,
        selected_time=selected_time,
    )


@bp.post("/prioritas/retensi")
@counselor_required
def purge_retention():
    raw_days = request.form.get("days", "180")
    allowed_days = {
        "180": "arsip > 1 semester (180 hari)",
        "0": "semua data simulasi",
    }
    if raw_days not in allowed_days:
        raw_days = "180"

    deleted = purge_old_records(days=int(raw_days))
    flash(
        f"Retensi dijalankan ({allowed_days[raw_days]}): {deleted} catatan dihapus dari sistem.",
        "info",
    )
    return redirect(url_for("counselor.priority"))