"""
GET /api/geolocation/
Returns IP-based geolocation data (demo).
"""
import json


def handler(request, response):
    method = request.get("REQUEST_METHOD", "")
    if method != "GET":
        response("405 Method Not Allowed", [("Allow", "GET"), ("Content-Type", "application/json")])
        return [json.dumps({"error": "Method not allowed"}).encode("utf-8")]

    headers = [("Content-Type", "application/json")]
    response("200 OK", headers)
    return [json.dumps({
        "ip": "14.178.179.190",
        "success": True,
        "type": "IPv4",
        "continent": "Asia",
        "continent_code": "AS",
        "country": "Vietnam",
        "country_code": "VN",
        "region": "Tinh Thanh Hoa",
        "region_code": "21",
        "city": "Thanh Hoa",
        "latitude": 19.7988637,
        "longitude": 105.7666721,
        "is_eu": False,
        "postal": "",
        "calling_code": "84",
        "capital": "Hanoi",
        "borders": "CN,KH,LA",
        "flag": {
            "img": "https://cdn.ipwhois.io/flags/vn.svg",
            "emoji": "🇻🇳",
            "emoji_unicode": "U+1F1FB U+1F1F3",
        },
        "connection": {
            "asn": 45899,
            "org": "Vietnam Posts and Telecommunications Group",
            "isp": "VNPT Corp",
            "domain": "vnpt.com.vn",
        },
        "timezone": {
            "id": "Asia/Bangkok",
            "abbr": "+07",
            "is_dst": False,
            "offset": 25200,
            "utc": "+07:00",
            "current_time": "2026-12-11T13:05:00+07:00",
        },
        "currency": {
            "name": "Vietnamese dong",
            "code": "VND",
            "symbol": "₫",
            "plural": "Vietnamese dong",
            "exchange_rate": 25974.028,
        },
    }).encode("utf-8")]


app = handler
