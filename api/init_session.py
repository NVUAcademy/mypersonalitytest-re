"""
POST /api/init-session/
Initializes a session for the quiz.
Body: {"current_url": "https://..."}
Response: {"ok": true, "session_id": "<32-hex>"}
"""
import json
import uuid
import re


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


def _session_cookie_value(session_data):
    return json.dumps(session_data, separators=(",", ":"))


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

    cookie_val = _session_cookie_value(session_data)
    headers = [
        ("Content-Type", "application/json"),
        ("Set-Cookie", f"session_data={cookie_val}; HttpOnly; Secure; SameSite=Lax; Path=/"),
        ("Set-Cookie", f"sessionid={session_id}; HttpOnly; Secure; SameSite=Lax; Path=/"),
        ("Set-Cookie", f"current_url={current_url}; Secure; SameSite=Lax; Path=/"),
    ]
    response("200 OK", headers)
    return [json.dumps({"ok": True, "session_id": session_id}).encode("utf-8")]


app = handler
