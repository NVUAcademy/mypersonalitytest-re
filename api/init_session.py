"""
POST /init-session/
Initializes a Django-style session for the quiz.
Body: {"current_url": "https://..."}
Response: {"ok": true, "session_id": "<32-hex>"}
"""
import json
import uuid


def handler(request, response):
    if request.method != "POST":
        response.status = 405
        response.headers["Allow"] = "POST"
        response.send(json.dumps({"error": "Method not allowed"}))
        return

    try:
        body = json.loads(request.body or "{}")
    except Exception:
        body = {}

    current_url = body.get("current_url", "")
    session_id = uuid.uuid4().hex

    # Set session cookie
    response.set_cookie(
        "sessionid",
        session_id,
        httponly=True,
        secure=True,
        samesite="Lax",
        path="/",
    )
    response.set_cookie(
        "current_url",
        current_url,
        httponly=False,
        secure=True,
        samesite="Lax",
        path="/",
    )

    response.headers["Content-Type"] = "application/json"
    response.send(json.dumps({"ok": True, "session_id": session_id}))
