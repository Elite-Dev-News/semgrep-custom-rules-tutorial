from collections.abc import Callable
from functools import wraps
from typing import Any

from flask import abort, session


def login_required(view: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        if session.get("user") != "admin":
            abort(401)
        return view(*args, **kwargs)

    return wrapped
