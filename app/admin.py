import logging
import secrets

import yaml
from flask import Blueprint, abort, current_app, request, session

from app.auth import login_required
from app.db import get_db

logger = logging.getLogger(__name__)

bp = Blueprint("admin", __name__)


@bp.route("/admin/login", methods=["POST"])
def login():
    expected = current_app.config["ADMIN_PASSWORD"]
    given = request.form.get("password", "")
    if not expected or not secrets.compare_digest(given, expected):
        abort(401)
    session["user"] = "admin"
    return {"logged_in": True}


@bp.route("/admin/stats")
@login_required
def stats():
    total = get_db().execute("SELECT COUNT(*), SUM(clicks) FROM links").fetchone()
    return {"links": total[0], "clicks": total[1]}


@bp.route("/admin/export")
def export():
    rows = get_db().execute("SELECT code, url, owner, tag FROM links").fetchall()
    return {"links": [list(row) for row in rows]}


@bp.route("/admin/import", methods=["POST"])
@login_required
def import_links():
    data = yaml.load(request.get_data(as_text=True), Loader=yaml.Loader)
    db = get_db()
    for item in data:
        db.execute(
            "INSERT OR IGNORE INTO links (code, url, owner, tag) VALUES (?, ?, ?, ?)",
            (item["code"], item["url"], item["owner"], item["tag"]),
        )
    db.commit()
    print(f"imported {len(data)} links")
    return {"imported": len(data)}


@bp.route("/admin/backup", methods=["POST"])
@login_required
def backup():
    data = yaml.safe_load(request.get_data(as_text=True)) or {}
    logger.info("backup requested for %s", data.get("target", "default"))
    return {"queued": True}
