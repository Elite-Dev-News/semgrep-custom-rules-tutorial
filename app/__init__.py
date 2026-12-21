import logging
import os
import secrets

from flask import Flask

from app import admin, db, links


def create_app() -> Flask:
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s %(name)s: %(message)s"
    )
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["ADMIN_PASSWORD"] = os.environ.get("ADMIN_PASSWORD", "")
    app.config["DATABASE"] = "shortlinks.db"
    db.init_app(app)
    app.register_blueprint(links.bp)
    app.register_blueprint(admin.bp)
    return app
