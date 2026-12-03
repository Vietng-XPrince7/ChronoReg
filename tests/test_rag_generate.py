"""Kiểm thử dựng prompt và chọn provider sinh câu trả lời (không cần model thật)."""
from unittest.mock import patch

import pytest

from src.rag import generate as g
from src.rag.versioning import VersionPlan


def _hit(doc_id, year, text, status="verified", dieu=""):
    return {"document": text, "distance": 0.1, "metadata": {
        "doc_id": doc_id, "academic_year": year, "year_status": status, "dieu_so": dieu}}


HITS = [_hit("hp-2025", "2025-2026", "Mức học phí 1.850.000 đồng/tháng. " * 100),
        _hit("hp-2026", "2026-2027", "Mức học phí 2.090.000 đồng/tháng.", dieu="Điều 2"),
        _hit("hp-x", "", "Đoạn chưa rõ năm", status="unknown")]


def test_prompt_contains_scope_years_and_trims_context():
    plan = VersionPlan("year", 2026, "x", (2026, 2025))
    user = g.build_user("Học phí là bao nhiêu?", HITS, plan, max_hits=2, max_chars=200)
    assert "2026-2027 và 2025-2026" in user
    assert "NĂM HỌC 2026-2027" in user and "NĂM HỌC 2025-2026" in user
    assert "hp-2026 - Điều 2 - năm học 2026-2027" in user
    assert "hp-x" not in user                         # vượt max_hits
    assert len(user) < 900                            # đoạn dài bị cắt
    assert user.rstrip().endswith("=== TRẢ LỜI ===")
    assert "(chưa duyệt)" in g.build_user("q", HITS, plan)   # chunk chưa duyệt được ghi rõ


def test_system_prompt_tells_the_model_to_write_its_own_answer():
    assert "bằng lời của bạn" in g.SYSTEM and "Không tìm thấy thông tin" in g.SYSTEM
    assert "không lấy mức của năm này để trả lời cho năm khác" in g.SYSTEM


def test_provider_none_returns_retrieved_text():
    out = g.generate("q", HITS, VersionPlan("all", None, "x"), {"llm": {"provider": "none"}})
    assert "hp-2025" in out and "hp-x" not in out


def test_provider_local_calls_the_model_with_system_and_user():
    seen = {}

    def fake_chat(provider, system, user, llm):
        seen.update(provider=provider, system=system, user=user, llm=llm)
        return "Câu trả lời do model viết."

    cfg = {"llm": {"provider": "local", "model": "m", "max_hits": 2, "max_context_chars": 50}}
    with patch.object(g, "_chat", fake_chat):
        out = g.generate("Học phí?", HITS, VersionPlan("latest", 2026, "x", (2026,)), cfg)
    assert out == "Câu trả lời do model viết."
    assert seen["provider"] == "local" and seen["system"] == g.SYSTEM
    assert "mới nhất" in seen["user"] and "Học phí?" in seen["user"]


def test_unknown_provider_is_rejected():
    with pytest.raises(ValueError):
        g._chat("khong-co", "s", "u", {})


def test_provider_gemini_rest_payload_and_response(monkeypatch, tmp_path):
    import io
    import json
    import urllib.request

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    env_file = tmp_path / ".env"
    env_file.write_text("GEMINI_API_KEY=test-gemini-key-123\n", encoding="utf-8")
    g.load_dotenv_if_present(env_file)

    captured = {}

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({
                "candidates": [{
                    "content": {
                        "parts": [
                            {"thought": True, "text": "internal reasoning"},
                            {"text": "Theo Quyết định 2377/QĐ-ĐHCN năm học 2026-2027, mức học phí là 2.090.000 đồng/tháng."},
                        ]
                    }
                }]
            }).encode("utf-8")

    def fake_urlopen(req, timeout=30.0):
        captured["url"] = req.full_url
        captured["headers"] = {k.lower(): v for k, v in req.header_items()}
        captured["body"] = json.loads(req.data.decode("utf-8"))
        captured["timeout"] = timeout
        return _FakeResp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    cfg = {"llm": {"provider": "gemini", "model": "gemini-2.5-flash", "max_new_tokens": 500, "temperature": 0.1}}
    out = g.generate("Học phí là bao nhiêu?", HITS, VersionPlan("latest", 2026, "x", (2026,)), cfg)

    assert "2.090.000 đồng/tháng" in out
    assert "internal reasoning" not in out
    assert captured["url"].endswith("/models/gemini-2.5-flash:generateContent")
    assert captured["headers"]["x-goog-api-key"] == "test-gemini-key-123"
    assert captured["body"]["systemInstruction"]["parts"][0]["text"] == g.SYSTEM
    assert captured["body"]["generationConfig"]["thinkingConfig"]["thinkingBudget"] == 0


def test_provider_gemini_missing_key_raises_clear_error(monkeypatch):
    monkeypatch.setattr(g, "_DOTENV_LOADED", True)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        g._gemini_chat("sys", "usr", {"model": "gemini-2.5-flash"})


def test_dotenv_utf8_bom_and_placeholder_rejection(monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    # 1. Placeholder Vietnamese text written with UTF-8 BOM must be rejected as unusable
    env_ph = tmp_path / ".env_ph"
    env_ph.write_bytes(b"\xef\xbb\xbfGEMINI_API_KEY=D\xc3\x81N_API_KEY_C\xe1\xbb\xa6A_B\xe1\xba\xa0N_V\xc3\x80O_\xc4\x90\xc3\x82Y\n")
    g.load_dotenv_if_present(env_ph)
    assert g.resolve_gemini_api_key({}) == ""
    assert g.has_llm_credentials({"llm": {"provider": "gemini"}}) is False

    # 2. Real ASCII key written with UTF-8 BOM is stripped cleanly and accepted
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    env_real = tmp_path / ".env_real"
    env_real.write_bytes(b"\xef\xbb\xbfGEMINI_API_KEY=test_valid_ascii_gemini_key_12345\n")
    g.load_dotenv_if_present(env_real)
    assert g.resolve_gemini_api_key({}) == "test_valid_ascii_gemini_key_12345"
    assert g.has_llm_credentials({"llm": {"provider": "gemini"}}) is True


def test_provider_gemini_aq_key_and_404_model_fallback(monkeypatch):
    import io
    import json
    import urllib.error
    import urllib.request

    monkeypatch.setenv("GEMINI_API_KEY", "AQ.FakeAIStudioKeyForUnitTest12345")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_VERTEXAI", raising=False)

    urls_called = []

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({
                "candidates": [{"content": {"parts": [{"text": "Mức học phí là 2.090.000 đồng/tháng."}]}}]
            }).encode("utf-8")

    def fake_urlopen(req, timeout=25.0):
        urls_called.append(req.full_url)
        if "gemini-2.5-flash:" in req.full_url:
            raise urllib.error.HTTPError(
                req.full_url, 404, "Not Found", {}, io.BytesIO(b'{"error":{"code":404,"message":"retired"}}')
            )
        return _FakeResp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    cfg = {"llm": {"provider": "gemini", "model": "gemini-2.5-flash"}}
    out = g.generate("Học phí?", HITS, VersionPlan("latest", 2026, "x", (2026,)), cfg)
    assert "2.090.000" in out
    assert len(urls_called) == 2
    assert urls_called[0].endswith("/models/gemini-2.5-flash:generateContent")
    assert urls_called[1].endswith("/models/gemini-3-flash-preview:generateContent")


def test_external_kb_and_open_world_gemini_fallback(monkeypatch):
    import json
    import urllib.request
    from src.rag.external_knowledge import load_external_kb, search_external_kb
    from src.rag.pipeline import answer

    entries = load_external_kb()
    assert len(entries) >= 12
    ktx_hits = search_external_kb("Ký túc xá Mỹ Đình ĐHQGHN đăng ký ở đâu?")
    assert ktx_hits and ktx_hits[0]["id"] == "ext-ktx-dhqghn"

    seen_prompts = []

    class _FakeGeminiResp:
        def __init__(self, txt: str):
            self._txt = txt

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({"candidates": [{"content": {"parts": [{"text": self._txt}]}}]}).encode("utf-8")

    def fake_urlopen(req, timeout=25.0):
        body = json.loads(req.data.decode("utf-8"))
        seen_prompts.append(body["contents"][0]["parts"][0]["text"])
        return _FakeGeminiResp("Câu trả lời hợp lý được Gemini sinh từ tri thức mở rộng.")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    cfg_open = {"llm": {"provider": "gemini", "api_key": "fake-key", "open_world_fallback": True}}

    # 1. Question matching external KB (outside 158 project regulation docs)
    out_ext = answer(
        "Tiền thuê phòng ký túc xá Mỹ Đình của ĐHQGHN năm 2026 là bao nhiêu một tháng?",
        mode="chrono_rag_llm",
        cfg=cfg_open,
    )
    assert out_ext["llm_used"] is True
    assert out_ext["answer_origin"] == "external_kb_gemini"
    assert out_ext["cited_doc_ids"] == []
    assert out_ext["sources"][0]["doc_id"] == "ext-ktx-dhqghn"
    assert "Ngoài dữ liệu" in out_ext["answer"]
    assert "ext-ktx-dhqghn" in seen_prompts[-1]

    # 2. Completely open-world question (outside both project docs and external KB)
    out_ow = answer("Giải thích ngắn gọn sự khác nhau giữa TCP và UDP?", mode="chrono_rag_llm", cfg=cfg_open)
    assert out_ow["llm_used"] is True
    assert out_ow["answer_origin"] == "open_world_gemini"
    assert out_ow["cited_doc_ids"] == []
    assert out_ow["sources"][0]["doc_id"] == "gemini-open-knowledge"
    assert "Ngoài dữ liệu" in out_ow["answer"]

    # 3. Strict-corpus flag disables open-world fallback even in chrono_rag_llm
    cfg_strict = {"llm": {"provider": "gemini", "api_key": "fake-key", "open_world_fallback": False}}
    out_strict = answer("Giải thích ngắn gọn sự khác nhau giữa TCP và UDP?", mode="chrono_rag_llm", cfg=cfg_strict)
    assert out_strict["llm_used"] is False
    assert out_strict["answer_origin"] == "extractive_abstention"
    assert "Không tìm thấy thông tin" in out_strict["answer"]


def test_httt_full_electives_and_compare_data_vs_external(monkeypatch):
    import json
    import urllib.request
    import src.rag.pipeline as pipe
    from src.rag.pipeline import answer

    # Reset cached singleton adapter so new curriculum parsing is verified fresh
    pipe._adapter = None

    # 1. Pure extractive mode already retrieves full 21 HTTT electives from noi_dung_chuong_trinh_dao_tao_httt
    out_ext_only = answer("Các môn học tự chọn ngành hệ thống thông tin bao gồm", mode="chrono_rag")
    assert "uet-tuan-noi-dung-chuong-trinh-dao-tao-httt-2022-2024-a57bca64" in out_ext_only["cited_doc_ids"]
    for expected_course in (
        "Quản lý dự án HTTT",
        "Công nghệ Blockchain",
        "Trí tuệ kinh doanh",
        "Phân tích dữ liệu dự báo",
        "Kỹ năng khởi nghiệp",
        "21 học phần",
    ):
        assert expected_course in out_ext_only["answer"]

    # 2. In chrono_rag_llm mode, arbiter compares Data vs External KB + Gemini and selects the superior answer
    call_idx = {"n": 0}

    class _FakeResp:
        def __init__(self, txt: str):
            self._txt = txt

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({"candidates": [{"content": {"parts": [{"text": self._txt}]}}]}).encode("utf-8")

    def fake_urlopen(req, timeout=25.0):
        call_idx["n"] += 1
        body = json.loads(req.data.decode("utf-8"))
        sys_txt = body["systemInstruction"]["parts"][0]["text"]
        if "bộ thẩm định" in sys_txt:
            return _FakeResp(
                "WINNER: HYBRID\n"
                "REASON: Phương án kết hợp bổ sung thêm các học phần tự chọn mới giai đoạn QH-2025 trở đi.\n"
                "---\n"
                "[Đã đối chiếu Data nội bộ & Tri thức mở rộng Gemini — Chọn phương án đầy đủ hơn]\n"
                "Danh sách đầy đủ gồm cả giai đoạn QH-2022–2024 (INT2045E, INT3231E, INT3224E...) và QH-2025+ (UET.AI3067...)."
            )
        return _FakeResp("Theo dữ liệu khóa QH-2022 đến QH-2024, ngành HTTT có 21 học phần tự chọn và bổ trợ.")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    cfg_cmp = {"llm": {"provider": "gemini", "api_key": "fake-key", "open_world_fallback": True, "compare_with_external": True}}
    out_cmp = answer("Các môn học tự chọn ngành hệ thống thông tin bao gồm", mode="chrono_rag_llm", cfg=cfg_cmp)
    assert out_cmp["llm_used"] is True
    assert out_cmp["answer_origin"] == "hybrid_data_and_external"
    assert out_cmp["comparison"]["evaluated"] is True
    assert out_cmp["comparison"]["winner"] == "hybrid_data_and_external"
    assert "UET.AI3067" in out_cmp["answer"]
    assert any(s["doc_id"] == "ext-httt-mon-tu-chon-dinh-huong" for s in out_cmp["sources"])


def test_deepseek_provider_and_sk_key_auto_routing(monkeypatch):
    import json
    import urllib.request

    monkeypatch.setenv("GEMINI_API_KEY", "sk-testdeepseekkey1234567890abcdef")
    monkeypatch.delenv("DEEPSEEK_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    captured = {}

    class _FakeDSResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({
                "choices": [{"message": {"content": "Mức học phí năm học 2026-2027 là 2.090.000 đồng/tháng."}, "finish_reason": "stop"}]
            }).encode("utf-8")

    def fake_urlopen(req, timeout=35.0):
        captured["url"] = req.full_url
        captured["headers"] = {k.lower(): v for k, v in req.header_items()}
        captured["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeDSResp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    cfg = {"llm": {"provider": "gemini", "model": "gemini-3-flash-preview"}}
    out = g.generate("Học phí là bao nhiêu?", HITS, VersionPlan("latest", 2026, "x", (2026,)), cfg)

    assert "2.090.000 đồng/tháng" in out
    assert captured["url"] == "https://api.deepseek.com/chat/completions"
    assert captured["headers"]["authorization"] == "Bearer sk-testdeepseekkey1234567890abcdef"
    assert captured["body"]["model"] == "deepseek-chat"
    assert captured["body"]["messages"][0]["role"] == "system"

