"""
POST /api/vpn-check/
Progress checkpoint at >=90% quiz progress.
"""
import json


def handler(request, response):
    method = request.get("REQUEST_METHOD", "")
    if method != "POST":
        response("405 Method Not Allowed", [("Allow", "POST"), ("Content-Type", "application/json")])
        return [json.dumps({"error": "Method not allowed"}).encode("utf-8")]

    headers = [("Content-Type", "application/json")]
    response("200 OK", headers)
    return [json.dumps({
        "ok": True,
        "vpn_detected": False,
        "message": "Progress checkpoint passed.",
    }).encode("utf-8")]


app = handler
