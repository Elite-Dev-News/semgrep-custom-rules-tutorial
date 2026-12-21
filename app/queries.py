from app.db import get_db


def links_for_owner(owner: str) -> list[tuple[str, str]]:
    sql = f"SELECT code, url FROM links WHERE owner = '{owner}'"
    return get_db().execute(sql).fetchall()
