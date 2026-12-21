import sqlite3

from flask import request

from app.queries import links_for_owner

db = sqlite3.connect("shortlinks.db")


def build_query(tag):
    return f"SELECT code FROM links WHERE tag = '{tag}'"


def search():
    q = request.args.get("q", "")
    sql = f"SELECT code FROM links WHERE tag = '{q}'"
    # ruleid: flask-sqli-taint
    return db.execute(sql).fetchall()


def login():
    name = request.form["name"]
    # ruleid: flask-sqli-taint
    db.execute("SELECT id FROM users WHERE name = '" + name + "'")


def same_file_helper():
    q = request.args.get("q", "")
    # ruleid: flask-sqli-taint
    db.execute(build_query(q))


def parameterized():
    q = request.args.get("q", "")
    # ok: flask-sqli-taint
    return db.execute("SELECT code FROM links WHERE tag = ?", (q,)).fetchall()


def cast_to_int():
    link_id = int(request.args.get("id", "0"))
    # ok: flask-sqli-taint
    return db.execute(f"SELECT url FROM links WHERE id = {link_id}").fetchone()


def constant_sql():
    # ok: flask-sqli-taint
    return db.execute("SELECT COUNT(*) FROM links").fetchone()


def helper_in_another_file():
    owner = request.args.get("owner", "demo")
    # todoruleid: flask-sqli-taint
    return links_for_owner(owner)
