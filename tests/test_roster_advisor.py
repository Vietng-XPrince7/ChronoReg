"""Unit tests for DeepSeek grounding on the 30-student x 26-course class roster."""
from __future__ import annotations

import json
import urllib.request

from src.api import roster_advisor as ra
from src.demo.class_roster import load_class_roster


def test_roster_intent_detection_and_guards():
    roster = load_class_roster()

    # 1. Pure public regulation queries (including "lớp học phần" / "lớp chất lượng cao") must NOT trigger roster grounding
    assert ra.detect_roster_intent("Mức học phí đại học hệ chuẩn năm học 2026-2027 là bao nhiêu?", roster)["is_roster_query"] is False
    assert ra.detect_roster_intent("Điều kiện tốt nghiệp loại Xuất sắc theo QĐ 3626?", roster)["is_roster_query"] is False
    assert ra.detect_roster_intent("Học phí lớp chất lượng cao năm học 2025-2026 là bao nhiêu?", roster)["is_roster_query"] is False
    assert ra.detect_roster_intent("Quy định hủy lớp học phần khi không đủ số lượng đăng ký?", roster)["is_roster_query"] is False

    # 1b. Natural class/student phrasings ("bạn nào học giỏi nhất lớp", "bạn mtp...", "bạn tâm...") MUST match
    i_top = ra.detect_roster_intent("bạn nào học giỏi nhất lớp", roster)
    assert i_top["is_roster_query"] is True
    assert {s["student_id"] for s in i_top["matched_students"]} >= {"24020002", "24020003"}
    assert ra.detect_roster_intent("bạn nào học giỏi nhất?", roster)["is_roster_query"] is True
    assert ra.detect_roster_intent("ai đứng đầu lớp?", roster)["is_roster_query"] is True

    i_mtp1 = ra.detect_roster_intent("bạn mtp còn bao nhiêu tín chỉ nữa thì tốt nghiệp được", roster)
    assert i_mtp1["is_roster_query"] is True
    assert [s["student_id"] for s in i_mtp1["matched_students"]] == ["24020001"]

    i_mtp2 = ra.detect_roster_intent("bạn mtp ngành cntt khóa k69 tích lũy 84 tín chỉ cần bao nhiêu tín chỉ nữa thì ra trường", roster)
    assert i_mtp2["is_roster_query"] is True
    assert [s["student_id"] for s in i_mtp2["matched_students"]] == ["24020001"]

    i_tam = ra.detect_roster_intent("bạn tâm còn thiếu bao nhiêu tín chỉ nữa", roster)
    assert i_tam["is_roster_query"] is True
    assert [s["student_id"] for s in i_tam["matched_students"]] == ["24020002"]

    # Guard: "bạn làm khóa luận" must NOT falsely match Phạm Thanh Lam
    assert ra.detect_roster_intent("Quy định khi bạn làm khóa luận tốt nghiệp năm 2025?", roster)["is_roster_query"] is False

    # 2. RED risk / exception requests must NOT be intercepted
    assert ra.detect_roster_intent("Xin ngoại lệ nâng điểm cho sinh viên 24020029 trong lớp", roster)["is_roster_query"] is False

    # 3. Student names (accented, unaccented, stage names, multiple students)
    i_multi = ra.detect_roster_intent("So sanh diem cua Son Tung va MCK voi K-ICM", roster)
    assert i_multi["is_roster_query"] is True
    matched_ids = [s["student_id"] for s in i_multi["matched_students"]]
    assert "24020001" in matched_ids  # Sơn Tùng MTP
    assert "24020014" in matched_ids  # MCK
    assert "24020016" in matched_ids  # K-ICM

    # 4. Unknown MSSV is caught and flagged
    i_unk = ra.detect_roster_intent("Cho xem bảng điểm của MSSV 24029999", roster)
    assert i_unk["is_roster_query"] is True
    assert i_unk["unknown_mssvs"] == ["24029999"]

    # 5. Course-in-class query matches exact course
    i_course = ra.detect_roster_intent("Môn Cấu trúc dữ liệu và giải thuật lớp mình có những ai bị trượt?", roster)
    assert i_course["is_roster_query"] is True
    assert any(c["ma_mon"] == "INT2210" for c in i_course["matched_courses"])


def test_roster_prompt_includes_all_30_students_and_multi_turn_deepseek(monkeypatch):
    roster = load_class_roster()
    monkeypatch.setenv("GEMINI_API_KEY", "sk-testdeepseekrosterkey1234567890")
    monkeypatch.delenv("DEEPSEEK_MODEL", raising=False)

    seen_payloads = []

    class _FakeDSResp:
        def __init__(self, content: str):
            self._content = content

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({
                "choices": [{"message": {"content": self._content}, "finish_reason": "stop"}]
            }).encode("utf-8")

    def fake_urlopen(req, timeout=35.0):
        seen_payloads.append(json.loads(req.data.decode("utf-8")))
        return _FakeDSResp("Sinh viên Phan Mạnh Quỳnh (24020007) có GPA cao nhưng ĐRL dưới 70.")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)

    # Turn 1: Ask about specific student by name
    r1 = ra.maybe_answer_roster_request(
        {"question": "Cho tôi xem điểm các môn của Phan Mạnh Quỳnh?", "experience": "advisor", "force_engine": "auto"},
        lambda: roster,
    )
    assert r1 is not None
    assert r1["metadata"]["model_name"] == "deepseek-chat"
    assert r1["context_token"].startswith("roster_ctx_v1.")
    user_msg_1 = seen_payloads[-1]["messages"][1]["content"]
    # All 30 students appear in table + zoomed-in 26-course transcript for 24020007
    assert "24020001 | Sơn Tùng MTP" in user_msg_1
    assert "24020030 | BTS" in user_msg_1
    assert "BẢNG ĐIỂM CHI TIẾT 26 MÔN HỌC" in user_msg_1
    assert "Sinh viên: Phan Mạnh Quỳnh (MSSV: 24020007)" in user_msg_1

    # Turn 2: Follow-up using pronoun referent + signed context token
    r2 = ra.maybe_answer_roster_request(
        {
            "question": "Tại sao bạn này lại trượt học bổng và kỳ tới cần cải thiện gì?",
            "experience": "advisor",
            "force_engine": "auto",
            "context_token": r1["context_token"],
        },
        lambda: roster,
    )
    assert r2 is not None
    user_msg_2 = seen_payloads[-1]["messages"][1]["content"]
    assert "Sinh viên: Phan Mạnh Quỳnh (MSSV: 24020007)" in user_msg_2
