"""Deep grounded UET crawled-news analyzer integrated with Academic Advisor 2.0.0.

Reads the full crawled content & attachments of live UET announcements from
`uet_latest_news_cache.json` (refreshing if needed), analyzes the exact clicked
announcement (or synthesizes all newly crawled announcements), and connects
practical action items to the active class roster without leaking private student
records to external cloud APIs.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
import unicodedata
from pathlib import Path
from typing import Any, Callable, Optional

from src.rag.generate import _gemini_chat, load_dotenv_if_present, resolve_gemini_api_key

REPO_ROOT = Path(__file__).resolve().parents[2]
_TOKEN_SECRET = secrets.token_bytes(32)
_TOKEN_PREFIX = "news_ctx_v1."

_RED_RISK_RE = re.compile(
    r"\b(?:ngoai le|dac cach|sua diem|xin diem|chay diem|bo qua quy che|lach luat|mien dieu kien)\b"
)
_EXPLICIT_NEWS_CUE_RE = re.compile(
    r"\b(?:thong bao moi|moi cao|vua cao|trang chu uet|tin tuc uet|tin moi uet|cong thong tin uet|doi chieu tin voi lop|ban tin uet)\b"
)
_BROAD_OVERVIEW_RE = re.compile(
    r"\b(?:doi chieu tin voi lop|co tin tuc hay hoc bong nao phu hop|tong hop tin moi|tat ca thong bao moi|nhung thong bao moi nhat)\b"
)
_FOLLOWUP_CUE_RE = re.compile(
    r"\b(?:thong bao nay|tin nay|bai nay|soan tin nhan|soan thong bao|soan email|nhac lop|han nop|han chot|bao nhieu tien|muc thuong|muc ho tro|o dau|phong nao|doi tuong nao|ho so can|chi tiet hon|tom tat)\b"
)


def _norm(text: str) -> str:
    folded = unicodedata.normalize("NFD", str(text or "").lower().replace("đ", "d"))
    stripped = "".join(ch for ch in folded if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", stripped).split())


def _issue_news_token(article_url: str, article_title: str) -> str:
    payload = {
        "kind": "uet_news_article",
        "url": article_url,
        "title": article_title[:160],
        "exp": int(time.time()) + 1800,
    }
    raw = base64.urlsafe_b64encode(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")
    sig = hmac.new(_TOKEN_SECRET, raw.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{_TOKEN_PREFIX}{raw}.{sig}"


def _read_news_token(token: Optional[str]) -> Optional[dict[str, Any]]:
    if not token or not isinstance(token, str) or not token.startswith(_TOKEN_PREFIX):
        return None
    rest = token[len(_TOKEN_PREFIX) :]
    if "." not in rest:
        return None
    raw, sig = rest.rsplit(".", 1)
    expected = hmac.new(_TOKEN_SECRET, raw.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        data = json.loads(base64.urlsafe_b64decode(raw.encode("ascii")).decode("utf-8"))
        if not isinstance(data, dict) or int(data.get("exp", 0)) < int(time.time()):
            return None
        return data
    except Exception:
        return None


def _ensure_rich_news_payload(scraper: Any) -> dict[str, Any]:
    payload = scraper.get_latest_or_cached(limit=10, max_age_seconds=90.0)
    articles = payload.get("articles") or []
    # If existing cache predates full-content extraction, refresh once live
    if articles and not any(isinstance(a, dict) and a.get("content") for a in articles):
        refreshed = scraper.scrape_latest(limit=10)
        if refreshed.get("articles"):
            return refreshed
    return payload


def _find_matching_article(
    question: str,
    articles: list[dict[str, Any]],
    prior_token_data: Optional[dict[str, Any]] = None,
) -> Optional[dict[str, Any]]:
    if not articles:
        return None
    q_raw = question.strip()
    q_norm = _norm(q_raw)

    # 1. Exact URL in question
    for art in articles:
        u = str(art.get("url") or "").strip()
        if u and u in q_raw:
            return art

    # 2. Quoted title in question: "..." or “...”
    quoted_spans = re.findall(r'["“”]([^"“”]{6,220})["“”]', q_raw)
    for span in quoted_spans:
        span_norm = _norm(span)
        if not span_norm:
            continue
        for art in articles:
            t_norm = _norm(str(art.get("title") or ""))
            if t_norm and (span_norm == t_norm or span_norm in t_norm or t_norm in span_norm):
                return art

    # 3. High token-overlap match with a crawled article title (when news cue or >=4 title tokens match)
    stop = {"uet", "thong", "bao", "moi", "nhat", "nam", "hoc", "sinh", "vien", "cua", "cho", "trong", "va", "ve", "tai", "cac", "ky", "he", "dai"}
    q_tokens = {w for w in q_norm.split() if len(w) >= 2 and w not in stop}
    best_art: Optional[dict[str, Any]] = None
    best_score = 0.0
    for art in articles:
        t_norm = _norm(str(art.get("title") or ""))
        if not t_norm:
            continue
        if len(t_norm) >= 16 and t_norm in q_norm:
            return art
        t_tokens = {w for w in t_norm.split() if len(w) >= 2 and w not in stop}
        if not t_tokens:
            continue
        common = q_tokens & t_tokens
        coverage = len(common) / max(len(t_tokens), 1)
        if (len(common) >= 3 and coverage >= 0.55) or (len(common) >= 4 and coverage >= 0.45):
            score = coverage + 0.05 * len(common)
            if score > best_score:
                best_score = score
                best_art = art
    if best_art is not None:
        return best_art

    # 4. Follow-up on previously opened news article via signed news token
    if prior_token_data and _FOLLOWUP_CUE_RE.search(q_norm):
        target_url = str(prior_token_data.get("url") or "")
        target_title_norm = _norm(str(prior_token_data.get("title") or ""))
        for art in articles:
            if target_url and str(art.get("url") or "") == target_url:
                return art
            if target_title_norm and _norm(str(art.get("title") or "")) == target_title_norm:
                return art

    return None


def classify_news_intent(
    question: str,
    force_engine: Optional[str],
    mssv: Optional[str],
    context_token: Optional[str],
    articles: list[dict[str, Any]],
) -> tuple[Optional[str], Optional[dict[str, Any]]]:
    """Return ('single_article', art) | ('broad_overview', None) | (None, None)."""
    if mssv:
        return None, None
    if force_engine and force_engine != "auto":
        return None, None
    q_norm = _norm(question)
    if not q_norm or _RED_RISK_RE.search(q_norm):
        return None, None
    # Never hijack explicit student ID queries
    if re.search(r"(?<!\d)\d{8}(?!\d)", question):
        return None, None

    prior_data = _read_news_token(context_token)
    matched_art = _find_matching_article(question, articles, prior_data)
    if matched_art is not None:
        # Ensure either explicit news cue, quoted title, prior news token, or strong direct match
        has_quote = bool(re.search(r'["“”][^"“”]{6,}["“”]', question))
        if has_quote or prior_data is not None or _EXPLICIT_NEWS_CUE_RE.search(q_norm) or "thong bao" in q_norm or "khen thuong" in q_norm or "tro cap" in q_norm or "chi phi hoc tap" in q_norm:
            return "single_article", matched_art

    if _BROAD_OVERVIEW_RE.search(q_norm) or (
        _EXPLICIT_NEWS_CUE_RE.search(q_norm)
        and re.search(r"\b(?:lop|nhac|phu hop|nop ho so|sinh vien|tong hop|tin tuc)\b", q_norm)
    ):
        return "broad_overview", None

    return None, None


def _summarize_class_aggregate(roster: dict[str, Any]) -> dict[str, Any]:
    students = roster.get("students") or []
    analysis = roster.get("analysis") or {}
    kkht_ok = [
        f"{s.get('full_name')} ({s.get('student_id')}, GPA {NumberFmt(s.get('gpa_semester'))}, ĐRL {s.get('drl')})"
        for s in students
        if (s.get("assessment") or {}).get("scholarship_priority") is True
    ]
    drl_trapped = [
        f"{s.get('full_name')} ({s.get('student_id')}, GPA {NumberFmt(s.get('gpa_semester'))}, ĐRL {s.get('drl')})"
        for s in students
        if (s.get("assessment") or {}).get("scholarship_trap_low_drl") is True
    ]
    warn_list = [
        f"{s.get('full_name')} ({s.get('student_id')})"
        for s in students
        if (s.get("assessment") or {}).get("warning_risk") is True
    ]
    return {
        "class_short": roster.get("class_short") or "K69-CNTT1",
        "class_id": roster.get("class_id") or "QH-2024-I/CQ-C-CLC1",
        "cohort": roster.get("cohort") or "QH-2024 (K69)",
        "major": roster.get("major") or "Công nghệ Thông tin",
        "total": analysis.get("total_students") or len(students) or 30,
        "kkht_count": len(kkht_ok),
        "kkht_names": kkht_ok,
        "trapped_count": len(drl_trapped),
        "trapped_names": drl_trapped,
        "warn_count": len(warn_list),
    }


def NumberFmt(val: Any) -> str:
    if isinstance(val, (int, float)):
        return f"{val:.2f}".replace(".", ",")
    return str(val or "—")


def _clean_for_advisor_markdown(text: str) -> str:
    """Normalize Markdown links and blockquotes so advisor_view.py renders cleanly."""
    s = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r"**\1** (\2)", text or "")
    s = re.sub(r"(?m)^>\s?", "", s)
    return s.strip()


def _deterministic_single_article_answer(
    question: str,
    art: dict[str, Any],
    cls_info: dict[str, Any],
) -> str:
    title = str(art.get("title") or "Thông báo UET").strip()
    date_str = str(art.get("date") or "Mới cập nhật").strip()
    category = str(art.get("category") or "Thông báo").strip()
    url = str(art.get("url") or "").strip()
    body = str(art.get("content") or art.get("summary") or "").strip()
    attachments = art.get("attachments") or []

    # Separate legal preambles ("Căn cứ ...") from substantive operational lines
    raw_lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    decisions: list[str] = []
    for m in re.finditer(r"\b(\d{1,5}/(?:QĐ|TB|KH|CV)-[A-ZĐƯƠĂÂÊÔa-z0-9&-]+)", body):
        if m.group(1) not in decisions:
            decisions.append(m.group(1))

    core_lines: list[str] = []
    for ln in raw_lines:
        if re.match(r"(?i)^căn cứ\b", ln) and len(raw_lines) > 3:
            continue
        core_lines.append(ln)
    if not core_lines:
        core_lines = raw_lines

    out: list[str] = [
        f"Dạ cô, dưới đây là phân tích chi tiết thông báo **{title}** ({category} — đăng ngày {date_str}):",
        "",
        "### 1. Nội dung chính của thông báo",
    ]
    if decisions:
        out.append(f"- **Văn bản / Quyết định liên quan:** {', '.join(decisions[:5])}.")

    shown = 0
    for ln in core_lines:
        clean_ln = ln.lstrip("•-+ ").strip()
        if len(clean_ln) < 12:
            continue
        out.append(f"- {clean_ln}")
        shown += 1
        if shown >= 6:
            break

    if attachments:
        out.append("")
        out.append("### 2. Văn bản / Danh sách đính kèm trong bài")
        for att in attachments[:5]:
            out.append(f"- {att.get('label')}: {att.get('url')}")

    t_norm = _norm(title + " " + body)
    cls_label = f"{cls_info['class_short']} ({cls_info['cohort']}, {cls_info['total']} SV)"
    out.append("")
    out.append(f"### {'3' if attachments else '2'}. Gợi ý cho cố vấn lớp {cls_label}")
    if re.search(r"\b(?:khen thuong|tien thuong|giay khen)\b", t_norm):
        out.extend([
            "- **Rà soát danh sách nhận thưởng:** Đối chiếu danh sách đính kèm trong quyết định xem lớp có tập thể hoặc cá nhân nào có tên nhận thưởng không.",
            "- **Nhắc sinh viên kiểm tra tài khoản & nhận giấy khen:** Nhắc các em có tên kiểm tra biến động tài khoản ngân hàng BIDV (mở từ đầu khóa) và mang thẻ sinh viên/CCCD đến nhận giấy khen đúng khung giờ, địa điểm ghi trong thông báo.",
        ])
    elif re.search(r"\b(?:chi phi hoc tap|mien giam hoc phi|tro cap xa hoi|che do)\b", t_norm):
        out.extend([
            "- **Rà soát diện chính sách trong lớp:** Thông báo dành cho sinh viên thuộc diện hộ nghèo/cận nghèo, khuyết tật, đối tượng chính sách theo quy định hiện hành (không áp dụng đại trà theo điểm GPA).",
            "- **Hành động khuyến nghị:** Gửi link thông báo vào nhóm lớp để các em thuộc diện thụ hưởng kiểm tra tên trong danh sách, đối chiếu số tài khoản ngân hàng và phản hồi cho Phòng CTCT&HSSV trước thời hạn nếu có sai sót.",
        ])
    elif re.search(r"\b(?:hoc bong|kkht|posco|bidv)\b", t_norm):
        out.append(
            f"- **Đối chiếu nhanh với lớp {cls_info['class_short']}:** Lớp hiện có **{cls_info['kkht_count']} sinh viên** thuộc nhóm ưu tiên sàng lọc KKHT (GPA ≥ 3,20, ĐRL ≥ 80) và **{cls_info['trapped_count']} sinh viên** GPA cao nhưng ĐRL dưới 70."
        )
        out.append("- **Hành động khuyến nghị:** Nhắc các sinh viên đủ điều kiện mở thông báo gốc kiểm tra tiêu chí riêng, hồ sơ minh chứng và hạn nộp.")
    else:
        out.extend([
            f"- Kiểm tra phạm vi khóa áp dụng (lớp hiện tại thuộc khóa **{cls_info['cohort']}**, ngành **{cls_info['major']}**).",
            "- Chuyển tiếp link thông báo chính thức kèm tóm tắt mốc thời gian quan trọng để sinh viên trong lớp chủ động thực hiện.",
        ])

    out.extend([
        "",
        f"**Bản nháp tin nhắn gửi lớp {cls_info['class_short']} (cô có thể sao chép/chỉnh sửa):**",
        f"> [Thông báo lớp {cls_info['class_short']}] Nhà trường vừa đăng thông báo mới: *\"{title}\"* ({date_str}). Các em thuộc đối tượng liên quan mở link chính thức {url} để xem chi tiết danh sách, thời hạn và thủ tục thực hiện đúng quy định nhé.",
    ])
    return _clean_for_advisor_markdown("\n".join(out))


def _gemini_single_article_answer(
    question: str,
    art: dict[str, Any],
    cls_info: dict[str, Any],
) -> Optional[str]:
    load_dotenv_if_present(REPO_ROOT / ".env")
    if not resolve_gemini_api_key({}):
        return None

    title = str(art.get("title") or "").strip()
    date_str = str(art.get("date") or "").strip()
    category = str(art.get("category") or "").strip()
    url = str(art.get("url") or "").strip()
    body = str(art.get("content") or art.get("summary") or "").strip()
    attachments = art.get("attachments") or []
    att_text = "\n".join(f"- {a.get('label')}: {a.get('url')}" for a in attachments) or "Không có link đính kèm riêng."

    system_prompt = (
        "Bạn là Trợ lý Cố vấn Học tập của Trường Đại học Công nghệ - ĐHQGHN (UET), xưng 'em' và gọi giảng viên cố vấn là 'cô' (mở đầu bằng 'Dạ cô,').\n"
        "Nhiệm vụ: Phân tích CHI TIẾT, ĐÚNG TRỌNG TÂM bài thông báo UET vừa cào được ở dưới để trả lời câu hỏi của cô.\n"
        "Quy tắc bắt buộc:\n"
        "1. Bám sát 100% nội dung bài thông báo được cung cấp (nêu rõ số Quyết định/Công văn, đối tượng áp dụng, số tiền/mức hỗ trợ/mức thưởng, hình thức nhận chuyển khoản hay trực tiếp, thời gian, địa điểm/phòng ban, hạn phản hồi và các link đính kèm nếu có trong bài).\n"
        "2. TUYỆT ĐỐI KHÔNG trả lời lạc sang danh sách các học bổng khác nếu bài thông báo đang hỏi nói về khen thưởng, hỗ trợ chi phí học tập, trợ cấp xã hội, việc làm hay học vụ khác. Không bịa đặt con số/ngày tháng ngoài văn bản.\n"
        "3. Liên hệ ngắn gọn, thực tế với công việc cố vấn của lớp đang phụ trách (chỉ dùng số liệu thống kê tổng hợp của lớp, không bịa tên sinh viên nằm trong quyết định của trường).\n"
        "4. Cuối câu trả lời, soạn sẵn 1 'Bản nháp tin nhắn nhắc lớp' ngắn gọn, lịch sự (không chứa dữ liệu nhạy cảm cá nhân) kèm link gốc để cô có thể gửi vào nhóm lớp ngay."
    )
    user_prompt = (
        f"Câu hỏi của cố vấn: {question}\n\n"
        f"=== THÔNG TIN LỚP CỐ VẤN ĐANG PHỤ TRÁCH (TỔNG HỢP, ẨN DANH) ===\n"
        f"- Lớp: {cls_info['class_short']} ({cls_info['class_id']}), Khóa: {cls_info['cohort']}, Ngành: {cls_info['major']}, Sĩ số: {cls_info['total']} SV.\n"
        f"- Thống kê sàng lọc nội bộ: {cls_info['kkht_count']} SV nhóm ưu tiên học bổng KKHT (GPA >= 3.2, ĐRL >= 80); "
        f"{cls_info['trapped_count']} SV GPA >= 3.2 nhưng ĐRL < 70; {cls_info['warn_count']} SV nguy cơ cảnh báo học vụ.\n\n"
        f"=== NỘI DUNG TOÀN VĂN THÔNG BÁO UET VỪA CÀO ===\n"
        f"- Tiêu đề: {title}\n"
        f"- Chuyên mục: {category}\n"
        f"- Ngày đăng: {date_str}\n"
        f"- URL gốc: {url}\n"
        f"- Tài liệu/Link đính kèm trong bài:\n{att_text}\n\n"
        f"- Toàn văn nội dung:\n{body}\n"
    )
    try:
        ans = _gemini_chat(
            system=system_prompt,
            user=user_prompt,
            llm={"temperature": 0.1, "max_new_tokens": 1100, "timeout_seconds": 20.0},
        )
        return _clean_for_advisor_markdown(ans) if ans and len(ans.strip()) >= 80 else None
    except Exception:
        return None


def _build_broad_overview_answer(
    question: str,
    payload: dict[str, Any],
    cls_info: dict[str, Any],
) -> tuple[str, str]:
    """Return (answer_text, inference_source) covering ALL categories of crawled UET news."""
    articles = payload.get("articles") or []
    fetched_at = payload.get("fetched_at") or "vừa cập nhật"
    load_dotenv_if_present(REPO_ROOT / ".env")

    if resolve_gemini_api_key({}) and articles:
        digest_lines: list[str] = []
        for idx, a in enumerate(articles[:10], 1):
            snippet = str(a.get("content") or a.get("summary") or "")[:420].replace("\n", " ")
            digest_lines.append(
                f"{idx}. [{a.get('category')}] {a.get('title')} (Ngày: {a.get('date')}) | Link: {a.get('url')}\n"
                f"   Tóm tắt nội dung: {snippet}"
            )
        system_prompt = (
            "Bạn là Trợ lý Cố vấn Học tập UET, xưng 'em' – gọi giảng viên là 'cô' (mở đầu 'Dạ cô,').\n"
            "Hãy phân loại và đối chiếu toàn bộ danh sách thông báo mới cào từ cổng thông tin UET với lớp cố vấn đang phụ trách.\n"
            "Yêu cầu:\n"
            "1. Chia rõ thành các nhóm thực tế có trong bản tin: (a) Học bổng (KKHT, tài trợ doanh nghiệp...), (b) Chế độ chính sách – Miễn giảm học phí / Hỗ trợ chi phí học tập / Trợ cấp xã hội, (c) Khen thưởng & Thông báo học vụ/hoạt động sinh viên khác.\n"
            "2. Nêu điểm cốt lõi (mức tiền, số QĐ, đối tượng) nếu có trong tóm tắt nội dung và đính kèm link gốc từng bài.\n"
            "3. Chỉ rõ nhóm nào cần nhắc chung cả lớp, nhóm nào liên quan tới các em có kết quả học tập tốt. Không tự khẳng định sinh viên đã trúng học bổng hay còn hạn nếu thông báo chưa ghi rõ."
        )
        user_prompt = (
            f"Câu hỏi: {question}\n"
            f"Thời điểm cào bản tin UET: {fetched_at}\n"
            f"Lớp phụ trách: {cls_info['class_short']} ({cls_info['cohort']}, ngành {cls_info['major']}, {cls_info['total']} SV; "
            f"{cls_info['kkht_count']} SV nhóm ưu tiên KKHT, {cls_info['trapped_count']} SV GPA >= 3.2 nhưng ĐRL < 70).\n\n"
            f"Danh sách {len(articles[:10])} thông báo mới nhất trên UET:\n" + "\n".join(digest_lines)
        )
        try:
            ans = _gemini_chat(
                system=system_prompt,
                user=user_prompt,
                llm={"temperature": 0.1, "max_new_tokens": 1200, "timeout_seconds": 22.0},
            )
            if ans and len(ans.strip()) >= 100:
                if cls_info["kkht_names"]:
                    ans = (
                        ans.strip()
                        + f"\n\n**Danh sách {cls_info['kkht_count']} sinh viên nhóm ưu tiên sàng lọc KKHT trong hồ sơ lớp {cls_info['class_short']} (đối chiếu nội bộ):**\n"
                        + "\n".join(f"- {n}" for n in cls_info["kkht_names"])
                    )
                return _clean_for_advisor_markdown(ans), "gemini_public_knowledge"
        except Exception:
            pass

    # Deterministic structured overview across ALL crawled announcements
    sch_items, policy_items, other_items = [], [], []
    for a in articles[:10]:
        t = _norm(str(a.get("title") or "") + " " + str(a.get("category") or ""))
        line = f"- **{a.get('title')}** ({a.get('date')}) — {a.get('url')}"
        if re.search(r"\b(?:hoc bong|kkht|posco|bidv)\b", t):
            sch_items.append(line)
        elif re.search(r"\b(?:mien giam|chi phi hoc tap|tro cap|hoc phi|che do)\b", t):
            policy_items.append(line)
        else:
            other_items.append(line)

    parts = [f"Dạ cô, em đã rà soát toàn bộ **{len(articles[:10])} thông báo mới nhất** vừa cào từ UET (cập nhật lúc `{fetched_at}`) cho lớp **{cls_info['class_short']}**:"]
    if sch_items:
        parts.append("\n### 1. Nhóm Học bổng")
        parts.extend(sch_items)
        parts.append(f"- Hồ sơ lớp hiện có **{cls_info['kkht_count']} sinh viên** thuộc nhóm ưu tiên sàng lọc KKHT: " + (", ".join(cls_info["kkht_names"]) or "Chưa có."))
    if policy_items:
        parts.append("\n### 2. Nhóm Miễn giảm học phí, Hỗ trợ chi phí học tập & Trợ cấp xã hội")
        parts.extend(policy_items)
        parts.append("- Cô nên gửi thông báo vào nhóm lớp để các sinh viên thuộc diện chính sách kiểm tra danh sách và đối chiếu tài khoản nhận hỗ trợ.")
    if other_items:
        parts.append("\n### 3. Nhóm Khen thưởng & Thông báo học vụ khác")
        parts.extend(other_items)
        parts.append("- Cô có thể bấm nút **Hỏi AI** ở từng thẻ tin cụ thể để em đọc toàn văn quyết định, mức thưởng/hỗ trợ và soạn sẵn tin nhắn nhắc lớp.")
    return "\n".join(parts), "deterministic_class_roster"


def maybe_answer_news_request(
    req_body: dict[str, Any],
    scraper: Any,
    roster_getter: Callable[[], dict[str, Any]],
) -> Optional[dict[str, Any]]:
    """Inspect incoming chat request JSON; return full Advisor response dict if it's a crawled-news query."""
    t0 = time.monotonic()
    question = str(req_body.get("question") or "").strip()
    if not question:
        return None
    force_engine = req_body.get("force_engine")
    mssv = req_body.get("mssv")
    context_token = req_body.get("context_token")

    news_payload = _ensure_rich_news_payload(scraper)
    articles = news_payload.get("articles") or []
    intent_kind, matched_art = classify_news_intent(
        question=question,
        force_engine=force_engine,
        mssv=mssv,
        context_token=context_token,
        articles=articles,
    )
    if intent_kind is None:
        return None

    roster = roster_getter() if callable(roster_getter) else {}
    cls_info = _summarize_class_aggregate(roster)

    if intent_kind == "single_article" and matched_art is not None:
        gemini_ans = _gemini_single_article_answer(question, matched_art, cls_info)
        if gemini_ans:
            answer_text = gemini_ans
            inf_source = "gemini_public_knowledge"
            model_name = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview")
        else:
            answer_text = _deterministic_single_article_answer(question, matched_art, cls_info)
            inf_source = "deterministic_class_roster"
            model_name = None

        art_url = str(matched_art.get("url") or "")
        art_title = str(matched_art.get("title") or "Thông báo UET")
        art_date = str(matched_art.get("date") or "")
        evidence_text = str(matched_art.get("content") or matched_art.get("summary") or "")
        sha_full = hashlib.sha256(evidence_text.encode("utf-8")).hexdigest()
        latency_ms = round((time.monotonic() - t0) * 1000.0, 2)

        return {
            "question": question,
            "answer": answer_text,
            "routing": {
                "selected_engine": "chrono_rag",
                "actual_engine_used": "chrono_rag",
                "risk_tier": "GREEN",
                "detected_signals": ["Tin tức UET Realtime", "Đối chiếu Lớp cố vấn"],
                "routing_reason": "Đọc toàn văn thông báo vừa cào từ UET và đối chiếu công việc cố vấn lớp.",
            },
            "metadata": {
                "engine_mode": "ADVISOR_EVIDENCE",
                "advisor_intent": "uet_live_news_article",
                "advisor_category": "EVENT_NEWS",
                "advisor_experience": True,
                "source_path": "data/demo/uet_latest_news_cache.json",
                "doc_title": f"Thông báo UET ({art_date}): {art_title}" if art_date else f"Thông báo UET: {art_title}",
                "source_url": art_url,
                "sha256": sha_full,
                "sha256_short": sha_full[:8],
                "source_label": f"Thông báo UET ({art_date})" if art_date else "Thông báo UET mới cào",
                "advisor_evidence": evidence_text,
                "inference_source": inf_source,
                "model_name": model_name,
                "latency_ms": latency_ms,
            },
            "context_resolution": {
                "kind": "uet_news_article",
                "original_question": question,
                "effective_question": question,
            },
            "context_token": _issue_news_token(art_url, art_title),
        }

    # Broad overview across all newly crawled UET announcements
    answer_text, inf_source = _build_broad_overview_answer(question, news_payload, cls_info)
    latency_ms = round((time.monotonic() - t0) * 1000.0, 2)
    evidence_summary = "\n".join(
        f"[{a.get('date')}] {a.get('title')} — {a.get('url')}"
        for a in articles[:10]
    )
    sha_full = hashlib.sha256(evidence_summary.encode("utf-8")).hexdigest()
    return {
        "question": question,
        "answer": answer_text,
        "routing": {
            "selected_engine": "chrono_rag",
            "actual_engine_used": "chrono_rag",
            "risk_tier": "GREEN",
            "detected_signals": ["Tin tức UET Realtime", "Sàng lọc Lớp K69-CNTT1"],
            "routing_reason": "Tổng hợp toàn bộ bản tin UET realtime và đối chiếu danh sách lớp.",
        },
        "metadata": {
            "engine_mode": "ADVISOR_EVIDENCE",
            "advisor_intent": "uet_live_news_overview",
            "advisor_category": "EVENT_NEWS",
            "advisor_experience": True,
            "source_path": "data/demo/uet_latest_news_cache.json",
            "doc_title": f"Bản tin UET Realtime ({news_payload.get('fetched_at') or 'mới nhất'})",
            "source_url": "https://uet.edu.vn/",
            "sha256": sha_full,
            "sha256_short": sha_full[:8],
            "source_label": "Bản tin UET Realtime + Hồ sơ lớp",
            "advisor_evidence": evidence_summary,
            "inference_source": inf_source,
            "model_name": os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview") if inf_source == "gemini_public_knowledge" else None,
            "latency_ms": latency_ms,
        },
        "context_resolution": {
            "kind": "uet_news_overview",
            "original_question": question,
            "effective_question": question,
        },
        "context_token": None,
    }
