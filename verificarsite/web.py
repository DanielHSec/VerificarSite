import asyncio
import time
from collections import deque
from threading import BoundedSemaphore, Lock

from flask import Flask, Response, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from .browser import catalog_js
from .checks.reputation import enabled
from .engine import analyze
from .similar import watch

app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=16384, TRUSTED_HOSTS=["127.0.0.1", "localhost", "[::1]"]
)
slots = BoundedSemaphore(3)
recent: deque[float] = deque()
lock = Lock()


def error(code: str, status: int) -> tuple[Response, int]:
    return jsonify(error={"code": code}), status


@app.before_request
def origin() -> tuple[Response, int] | None:
    if request.method == "POST":
        if (
            request.headers.get("Origin", request.host_url[:-1])
            != request.host_url[:-1]
            or request.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin"
        ):
            return error("origin", 403)
    return None


@app.after_request
def protect(response: Response) -> Response:
    response.headers.update(
        {
            "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Cross-Origin-Resource-Policy": "same-origin",
            "X-Frame-Options": "DENY",
            "Cache-Control": "no-store",
        }
    )
    return response


@app.errorhandler(Exception)
def internal(exc: Exception) -> tuple[Response, int]:
    if isinstance(exc, HTTPException):
        return error("request", exc.code or 400)
    return error("internal", 500)


@app.get("/")
def index() -> str:
    return render_template("index.html", mode="local", vt="on" if enabled() else "off")


@app.get("/health")
def health() -> Response:
    return jsonify(status="ok")


@app.post("/api/v1/marca")
@app.post("/api/v1/analises")
def api() -> Response | tuple[Response, int]:
    now = time.monotonic()
    with lock:
        while recent and now - recent[0] >= 60:
            recent.popleft()
        if len(recent) >= 20:
            return error("limit", 429)
        recent.append(now)
    data = request.get_json(silent=True)
    brand = request.path == "/api/v1/marca"
    if (
        request.mimetype != "application/json"
        or not isinstance(data, dict)
        or set(data) != ({"url", "owner"} if brand else {"url"})
        or (brand and data.get("owner") is not True)
        or not isinstance(data["url"], str)
    ):
        return error("request", 400)
    if not slots.acquire(blocking=False):
        return error("busy", 429)
    try:
        return jsonify(asyncio.run((watch if brand else analyze)(data["url"])))
    except ValueError:
        return error("url", 422)
    finally:
        slots.release()


def serve() -> None:
    from waitress import serve as run

    run(app, host="127.0.0.1", port=5000, max_request_body_size=16384, threads=6)


@app.get("/static/catalog.js")
def catalog() -> Response:
    return Response(catalog_js(), mimetype="text/javascript")
