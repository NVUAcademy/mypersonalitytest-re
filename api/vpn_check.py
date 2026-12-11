"""
POST /api/vpn-check/
Progress checkpoint at >=90% quiz progress.
"""
import json


def handler(request, response):
    if request.method != "POST":
        response.status = 405
        response.headers["Allow"] = "POST"
        response.send(json.dumps({"error": "Method not allowed"}))
        return

    response.headers["Content-Type"] = "application/json"
    response.send(json.dumps({
        "ok": True,
        "vpn_detected": False,
        "message": "Progress checkpoint passed.",
    }))


app = handler
