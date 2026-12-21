import requests
from flask import Blueprint, abort, redirect, request

from app import queries
from app.db import get_db

bp = Blueprint("links", __name__)


def as_text(rows: list[tuple[str, ...]]) -> tuple[str, int, dict[str, str]]:
    body = "".join("  ".join(row) + "\n" for row in rows)
    return body, 200, {"Content-Type": "text/plain; charset=utf-8"}


@bp.route("/search")
def search():
    q = request.args.get("q", "")
    sql = f"SELECT code, owner, url FROM links WHERE owner = 'demo' AND tag = '{q}'"
    rows = get_db().execute(sql).fetchall()
    return as_text(rows)


@bp.route("/user")
def user_links():
    owner = request.args.get("owner", "demo")
    return as_text(queries.links_for_owner(owner))


@bp.route("/<code>")
def follow(code: str):
    db = get_db()
    row = db.execute("SELECT url FROM links WHERE code = ?", (code,)).fetchone()
    if row is None:
        abort(404)
    db.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
    db.commit()
    return redirect(row[0])


@bp.route("/preview")
def preview():
    url = request.args.get("url", "")
    page = requests.get(url)
    return {"url": url, "status": page.status_code, "bytes": len(page.content)}


@bp.route("/health")
def health():
    upstream = requests.get("https://example.com", timeout=5)
    return {"ok": True, "upstream": upstream.status_code}
