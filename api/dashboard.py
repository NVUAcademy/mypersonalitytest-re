"""
GET /dashboard/
Show personality test result dashboard.
"""
import json


def handler(request, response):
    cookies = getattr(request, "cookies", {}) or {}
    session_id = cookies.get("sessionid")

    # In-memory store is shared with quiz.py via the module-level SESSIONS dict.
    # Since each serverless function invocation is isolated, we use a module-level
    # mutable dict imported from quiz.
    import importlib
    quiz_mod = importlib.import_module("api.quiz")
    SESSIONS = quiz_mod.SESSIONS

    session = SESSIONS.get(session_id) if session_id else None

    if not session or not session.get("submitted"):
        response.status = 302
        response.headers["Location"] = "/quiz/"
        response.send("")
        return

    personality = session.get("personality", {})
    dominant = session.get("dominant", "")

    response.headers["Content-Type"] = "application/json"
    response.send(json.dumps({
        "ok": True,
        "session_id": session_id,
        "gender": session.get("gender"),
        "age_group": session.get("age_group"),
        "personality": personality,
        "dominant_trait": dominant,
        "dominant_title": {
            "openness": "Nhà Du Hành Ý Tưởng",
            "conscientiousness": "Nhà Đạt Thành",
            "extraversion": "Người Hoa Lưới",
            "agreeableness": "Người Thông Thương",
            "neuroticism": "Nhân Tính Cảm Xúc",
        }.get(dominant, ""),
        "description": {
            "openness": "Bạn mang trí tưởng tượng phong phú, thích trải nghiệm điều mới và luôn mang apertura nhận thức.",
            "conscientiousness": "Bạn cóquence chặt chẽ, kiên persist và luôn hoàn thành công việc đúng hạn.",
            "extraversion": "Bạn năng lượng cao, thích giao tiếp và nạp năng lượng từ sự tương tác xã hội.",
            "agreeableness": "Bạn hòa đồng, lòng từ bi cao và luôn quan tâm đến sự phúc lợi của người khác.",
            "neuroticism": "Bạn cảm nhận cảm xúc sâu sắc và phản ứng mạnh mẽ với căng thẳng trong cuộc sống.",
        }.get(dominant, ""),
        "submitted": True,
    }))
