"""
POST /api/init-session/
Initializes a session for the quiz.
Body: {"current_url": "https://..."}
Response: {"ok": true, "session_id": "<32-hex>"}

Session state travels in a URL-encoded cookie because Vercel serverless
invocations are stateless: there is no shared memory between requests.
Only the fields the rest of the flow needs are stored, so the cookie stays
well under the 4 KB per-cookie browser limit.
"""
import json
import uuid
import re
from urllib.parse import quote, unquote


SESSION_COOKIE = "session_data"


def _parse_cookies(cookie_header):
    cookies = {}
    if not cookie_header:
        return cookies
    for part in cookie_header.split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            cookies[k] = v
    return cookies


def _read_body(request):
    try:
        content_length = int(request.get("CONTENT_LENGTH", 0) or 0)
    except (ValueError, TypeError):
        content_length = 0
    wsgi_input = request.get("wsgi.input")
    if wsgi_input and content_length > 0:
        return wsgi_input.read(content_length)
    return b""


def encode_session(session_data):
    """Serialize session state into a cookie-safe value."""
    raw = json.dumps(session_data, separators=(",", ":"))
    return quote(raw, safe="")


def decode_session(raw_value):
    """Inverse of encode_session; returns None on anything malformed."""
    if not raw_value:
        return None
    try:
        return json.loads(unquote(raw_value))
    except Exception:
        return None


def get_session(request):
    cookies = _parse_cookies(request.get("HTTP_COOKIE", ""))
    return decode_session(cookies.get(SESSION_COOKIE))


def session_headers(session_data):
    return [
        ("Set-Cookie", f"{SESSION_COOKIE}={encode_session(session_data)}; HttpOnly; Secure; SameSite=Lax; Path=/"),
    ]


def handler(request, response):
    method = request.get("REQUEST_METHOD", "")
    if method != "POST":
        response("405 Method Not Allowed", [("Allow", "POST"), ("Content-Type", "application/json")])
        return [json.dumps({"error": "Method not allowed"}).encode("utf-8")]

    try:
        body = json.loads(_read_body(request) or b"{}")
    except Exception:
        body = {}

    current_url = body.get("current_url", "")
    session_id = uuid.uuid4().hex

    session_data = {
        "session_id": session_id,
        "current_url": current_url,
        "gender": None,
        "age_group": None,
        "submitted": False,
    }

    m = re.search(r"[?&]gender=([MF])", current_url)
    if m:
        session_data["gender"] = m.group(1)
    m = re.search(r"[?&]age=([^&]+)", current_url)
    if m:
        session_data["age_group"] = m.group(1)

    headers = [("Content-Type", "application/json")] + session_headers(session_data)
    response("200 OK", headers)
    return [json.dumps({"ok": True, "session_id": session_id}).encode("utf-8")]


app = handler
