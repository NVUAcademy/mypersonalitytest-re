"""
GET /api/payment/  - payment page info
POST /api/payment/ - process payment (demo)
"""
import json


def handler(request, response):
    method = request.get("REQUEST_METHOD", "")

    if method == "GET":
        headers = [("Content-Type", "application/json")]
        response("200 OK", headers)
        return [json.dumps({
            "ok": True,
            "page": "payment",
            "message": "Payment page. Email is collected here before final submission.",
            "currency": "VND",
            "price": 99000,
        }).encode("utf-8")]

    if method == "POST":
        try:
            content_length = int(request.get("CONTENT_LENGTH", 0) or 0)
        except (ValueError, TypeError):
            content_length = 0
        wsgi_input = request.get("wsgi.input")
        body_bytes = wsgi_input.read(content_length) if wsgi_input and content_length > 0 else b"{}"
        try:
            body = json.loads(body_bytes)
        except Exception:
            body = {}

        email = body.get("email", "")
        headers = [("Content-Type", "application/json")]
        response("200 OK", headers)
        return [json.dumps({
            "ok": True,
            "email": email,
            "message": "Payment processed (demo). Redirect to /dashboard/.",
            "redirect": "/dashboard/",
        }).encode("utf-8")]

    response("405 Method Not Allowed", [("Allow", "GET, POST"), ("Content-Type", "application/json")])
    return [json.dumps({"error": "Method not allowed"}).encode("utf-8")]


app = handler
