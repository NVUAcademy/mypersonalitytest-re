"""
POST /vpn-check/
Fired at >=90% quiz progress. Anti-fraud / progress checkpoint.
"""
import json


def handler(request, response):
    if request.method != "POST":
        response.status = 405
        response.headers["Allow"] = "POST"
        response.send(json.dumps({"error": "Method not allowed"}))
        return

    # In production, integrate with a real VPN/IP reputation service.
    response.headers["Content-Type"] = "application/json"
    response.send(json.dumps({
        "ok": True,
        "vpn_detected": False,
        "message": "Progress checkpoint passed.",
    }))
