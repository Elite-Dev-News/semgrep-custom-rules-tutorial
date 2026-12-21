from flask import Blueprint

from app.auth import login_required

bp = Blueprint("admin", __name__)


@bp.route("/admin/export")
# ruleid: flask-route-missing-login
def export():
    return {}


@bp.post("/admin/users")
# ruleid: flask-route-missing-login
def create_user():
    return {}


@login_required
@bp.route("/admin/wrong-order")
# todoruleid: flask-route-missing-login
def wrong_order():
    return {}


@bp.route("/admin/stats")
@login_required
# ok: flask-route-missing-login
def stats():
    return {}


@bp.route("/health")
# ok: flask-route-missing-login
def health():
    return {}
