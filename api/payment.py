"""
GET /payment/  - payment page (collect email, show pricing)
POST /payment/ - process payment, create order
"""
import json


def handler(request, response):
    if request.method == "GET":
        response.headers["Content-Type"] = "application/json"
        response.send(json.dumps({
            "ok": True,
            "page": "payment",
            "message": "Payment page. Email is collected here before final submission.",
            "currency": "VND",
            "price": 99000,
        }))
        return

    if request.method == "POST":
        try:
            body = json.loads(request.body or "{}")
        except Exception:
            body = {}

        email = body.get("email", "")
        response.headers["Content-Type"] = "application/json"
        response.send(json.dumps({
            "ok": True,
            "email": email,
            "message": "Payment processed (demo). Redirect to /dashboard/.",
            "redirect": "/dashboard/",
        }))
        return

    response.status = 405
    response.headers["Allow"] = "GET, POST"
    response.send(json.dumps({"error": "Method not allowed"}))
