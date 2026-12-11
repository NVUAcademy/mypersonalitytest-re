"""
GET /api/dashboard/
Show personality test result dashboard.
"""
import json


TITLES = {
    "openness": "Nhà Du Hành Ý Tưởng",
    "conscientiousness": "Nhà Đạt Thành",
    "extraversion": "Người Hoa Lưới",
    "agreeableness": "Người Thông Thương",
    "neuroticism": "Nhân Tính Cảm Xúc",
}

DESCRIPTIONS = {
    "openness": "Bạn mang trí tưởng tượng phong phú, thích trải nghiệm điều mới và luôn mang apertura nhận thức.",
    "conscientiousness": "Bạn cóquence chặt chẽ, kiên persist và luôn hoàn thành công việc đúng hạn.",
    "extraversion": "Bạn năng lượng cao, thích giao tiếp và nạp năng lượng từ sự tương tác xã hội.",
    "agreeableness": "Bạn hòa đồng, lòng từ bi cao và luôn quan tâm đến sự phúc lợi của người khác.",
    "neuroticism": "Bạn cảm nhận cảm xúc sâu sắc và phản ứng mạnh mẽ với căng thẳng trong cuộc sống.",
}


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


def _get_session_data(cookies):
    raw = cookies.get("session_data")
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def handler(request, response):
    cookie_header = request.get("HTTP_COOKIE", "")
    cookies = _parse_cookies(cookie_header)
    session_data = _get_session_data(cookies)

    if not session_data or not session_data.get("submitted"):
        response("302 Found", [("Location", "/quiz/"), ("Content-Type", "text/html")])
        return [b""]

    personality = session_data.get("personality", {})
    dominant = session_data.get("dominant", "")

    headers = [("Content-Type", "application/json")]
    response("200 OK", headers)
    return [json.dumps({
        "ok": True,
        "session_id": session_data.get("session_id"),
        "gender": session_data.get("gender"),
        "age_group": session_data.get("age_group"),
        "personality": personality,
        "dominant_trait": dominant,
        "dominant_title": TITLES.get(dominant, ""),
        "description": DESCRIPTIONS.get(dominant, ""),
        "submitted": True,
    }).encode("utf-8")]


app = handler
