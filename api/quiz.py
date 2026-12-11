"""
GET /quiz/  - serve quiz page (session-gated)
POST /quiz/ - submit quiz answers, return personality result redirect
"""
import json
import uuid


# In-memory session store (demo). In production, use Vercel KV / Redis / Postgres.
SESSIONS = {}

# Personality trait mapping (Big Five-ish). Each question id maps to a trait and polarity.
TRAIT_MAP = {
    "1": ("neuroticism", 1), "2": ("extraversion", 1), "3": ("openness", 1),
    "4": ("agreeableness", 1), "5": ("conscientiousness", 1),
    "6": ("neuroticism", -1), "7": ("extraversion", 1), "8": ("openness", 1),
    "9": ("agreeableness", -1), "10": ("conscientiousness", 1),
    "11": ("neuroticism", 1), "12": ("extraversion", 1), "13": ("neuroticism", 1),
    "14": ("agreeableness", 1), "15": ("conscientiousness", 1),
    "16": ("extraversion", -1), "17": ("extraversion", 1), "18": ("openness", 1),
    "19": ("agreeableness", -1), "20": ("conscientiousness", 1),
    "21": ("conscientiousness", -1), "22": ("extraversion", 1), "23": ("openness", 1),
    "24": ("extraversion", 1), "25": ("conscientiousness", 1),
    "26": ("neuroticism", 1), "27": ("extraversion", 1), "28": ("openness", 1),
    "29": ("agreeableness", 1), "30": ("conscientiousness", -1),
    "31": ("neuroticism", 1), "32": ("extraversion", 1), "33": ("openness", 1),
    "34": ("agreeableness", 1), "35": ("conscientiousness", 1),
    "36": ("neuroticism", 1), "37": ("extraversion", 1), "38": ("openness", 1),
    "39": ("agreeableness", -1), "40": ("conscientiousness", -1),
    "41": ("neuroticism", 1), "42": ("extraversion", 1), "43": ("agreeableness", 1),
    "44": ("agreeableness", 1), "45": ("conscientiousness", 1),
    "46": ("extraversion", -1), "47": ("extraversion", 1), "48": ("openness", -1),
    "49": ("neuroticism", 1), "50": ("conscientiousness", 1),
    "51": ("conscientiousness", 1), "52": ("extraversion", 1), "53": ("openness", -1),
    "54": ("extraversion", 1), "55": ("conscientiousness", 1),
    "56": ("neuroticism", 1), "57": ("extraversion", 1), "58": ("agreeableness", -1),
    "59": ("agreeableness", 1), "60": ("conscientiousness", -1),
    "61": ("neuroticism", 1), "62": ("extraversion", -1), "63": ("openness", 1),
    "64": ("agreeableness", 1), "65": ("conscientiousness", 1),
    "66": ("neuroticism", 1), "67": ("extraversion", -1), "68": ("openness", -1),
    "69": ("agreeableness", -1), "70": ("conscientiousness", -1),
    "71": ("neuroticism", 1), "72": ("extraversion", 1), "73": ("neuroticism", 1),
    "74": ("agreeableness", -1), "75": ("conscientiousness", -1),
    "76": ("extraversion", -1), "77": ("conscientiousness", 1), "78": ("openness", -1),
    "79": ("agreeableness", -1), "80": ("conscientiousness", -1),
    "81": ("conscientiousness", 1), "82": ("extraversion", 1), "83": ("openness", -1),
    "84": ("extraversion", 1), "85": ("conscientiousness", -1),
    "86": ("neuroticism", 1), "87": ("extraversion", 1), "88": ("agreeableness", -1),
    "89": ("agreeableness", -1), "90": ("conscientiousness", -1),
    "91": ("extraversion", 1), "92": ("extraversion", -1), "93": ("openness", 1),
    "94": ("agreeableness", -1), "95": ("conscientiousness", 1),
    "96": ("neuroticism", -1), "97": ("extraversion", -1), "98": ("openness", -1),
    "99": ("agreeableness", -1), "100": ("conscientiousness", -1),
    "101": ("extraversion", 1), "102": ("extraversion", -1), "103": ("agreeableness", -1),
    "104": ("agreeableness", -1), "105": ("conscientiousness", -1),
    "106": ("extraversion", 1), "107": ("conscientiousness", -1), "108": ("openness", -1),
    "109": ("agreeableness", -1), "110": ("conscientiousness", -1),
    "111": ("conscientiousness", 1), "112": ("extraversion", 1), "113": ("openness", -1),
    "114": ("agreeableness", -1), "115": ("conscientiousness", -1),
    "116": ("neuroticism", -1), "117": ("extraversion", 1), "118": ("agreeableness", -1),
    "119": ("agreeableness", -1), "120": ("conscientiousness", -1),
    "121": ("extraversion", 1), "122": ("agreeableness", -1), "123": ("agreeableness", -1),
    "124": ("agreeableness", -1), "125": ("conscientiousness", 1),
}

TRAIT_LABELS = {
    "openness": "Mở chiều",
    "conscientiousness": "Trách nhiệm",
    "extraversion": "Hướng ngoài",
    "agreeableness": "Hòa đồng",
    "neuroticism": "Cảm xúc",
}

TITLES = {
    "openness": "Nhà Du Hành Ý Tưởng",
    "conscientiousness": "Nhà Đạt Thành",
    "extraversion": "Người Hoa Lưới",
    "agreeableness": "Người Thông Thương",
    "neuroticism": "Nhân Tính Cảm Xúc",
}

DESCRIPTIONS = {
    "openness": "Bạn mang trí tưởng tượng phong phú, thích trải nghiệm điều mới và luôn mang apertura nhận thức.",
    "conscientiousness": "Bạn cóquence chặt chẽ, kiên trì và luôn hoàn thành công việc đúng hạn.",
    "extraversion": "Bạn năng lượng cao, thích giao tiếp và nạp năng lượng từ sự tương tác xã hội.",
    "agreeableness": "Bạn hòa đồng, lòng từ bi cao và luôn quan tâm đến sự phúc lợi của người khác.",
    "neuroticism": "Bạn cảm nhận cảm xúc sâu sắc và phản ứng mạnh mẽ với căng thẳng trong cuộc sống.",
}


def _session_id_from_request(request):
    # Vercel serverless functions receive cookies via request.cookies
    cookies = getattr(request, "cookies", {}) or {}
    return cookies.get("sessionid")


def _get_session(request):
    sid = _session_id_from_request(request)
    if not sid:
        return None
    return SESSIONS.get(sid)


def _set_session_cookie(response, session_id):
    response.set_cookie(
        "sessionid",
        session_id,
        httponly=True,
        secure=True,
        samesite="Lax",
        path="/",
    )


def _compute_personality(answers, gender=None, age_group=None):
    """Compute Big Five scores from answers dict {question_id: 1-5}."""
    scores = {trait: 0 for trait in TRAIT_LABELS}
    counts = {trait: 0 for trait in TRAIT_LABELS}

    for qid, val in answers.items():
        if qid not in TRAIT_MAP:
            continue
        trait, polarity = TRAIT_MAP[qid]
        # val: 1 = Strongly Agree ... 5 = Strongly Disagree
        # Convert to a 0..1 score where higher = more of the trait
        score = (6 - val) / 5.0 if polarity == 1 else (val - 1) / 5.0
        scores[trait] += score
        counts[trait] += 1

    result = {}
    dominant = None
    dominant_score = -1
    for trait in TRAIT_LABELS:
        if counts[trait] > 0:
            avg = scores[trait] / counts[trait]
        else:
            avg = 0.0
        # Apply simple demographic adjustment if provided
        if gender and age_group:
            if gender == "F" and trait == "agreeableness":
                avg = min(1.0, avg + 0.05)
            if age_group and age_group.startswith("25") and trait == "conscientiousness":
                avg = min(1.0, avg + 0.05)
        result[trait] = round(avg, 3)
        if avg > dominant_score:
            dominant_score = avg
            dominant = trait

    return result, dominant


def handler(request, response):
    session = _get_session(request)
    if not session:
        response.status = 302
        response.headers["Location"] = "/"
        response.send("")
        return

    if request.method == "GET":
        # Serve the quiz HTML (static file already deployed). Just return 200 with a small payload.
        response.headers["Content-Type"] = "application/json"
        response.send(json.dumps({
            "ok": True,
            "session_id": session.get("session_id"),
            "current_url": session.get("current_url"),
            "message": "Quiz page served at /quiz/ (static HTML).",
        }))
        return

    if request.method == "POST":
        try:
            body = json.loads(request.body or "{}")
        except Exception:
            body = {}

        answers = body.get("answers", {})
        if isinstance(answers, str):
            try:
                answers = json.loads(answers)
            except Exception:
                answers = {}

        gender = session.get("gender")
        age_group = session.get("age_group")

        # Extract gender/age from current_url if stored
        current_url = session.get("current_url", "")
        import re
        m = re.search(r"[?&]gender=([MF])", current_url)
        if m:
            gender = m.group(1)
        m = re.search(r"[?&]age=([^&]+)", current_url)
        if m:
            age_group = m.group(1)

        personality, dominant = _compute_personality(answers, gender, age_group)

        session["personality"] = personality
        session["dominant"] = dominant
        session["answers"] = answers
        session["submitted"] = True
        SESSIONS[session["session_id"]] = session

        response.headers["Content-Type"] = "application/json"
        response.send(json.dumps({
            "ok": True,
            "personality": personality,
            "dominant_trait": dominant,
            "dominant_title": TITLES.get(dominant, ""),
            "description": DESCRIPTIONS.get(dominant, ""),
            "redirect": "/dashboard/",
        }))
        return

    response.status = 405
    response.headers["Allow"] = "GET, POST"
    response.send(json.dumps({"error": "Method not allowed"}))
