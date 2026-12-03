"""DeepSeek / Cloud-LLM grounded analyzer over the active class student roster.

Allows DeepSeek (or Gemini) to inspect the live class roster (`students.jsonl`,
`courses.jsonl`, `grades.jsonl`, plus student Todo/Appointment notes and relevant
UET regulation clauses) to answer any natural-language question about individual
students, comparisons between students, course grade distributions, or whole-class
academic standing.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
import time
import unicodedata
from pathlib import Path
from typing import Any, Callable, Optional

from src.api.advisor_service import format_single_student_text, precheck_single_student
from src.demo.class_roster import analyze_class_roster, format_roster_facts_text, load_class_roster
from src.rag.generate import _gemini_chat, has_llm_credentials, load_dotenv_if_present

REPO_ROOT = Path(__file__).resolve().parents[2]
_TOKEN_SECRET = secrets.token_bytes(32)
_TOKEN_PREFIX = "roster_ctx_v1."

_RED_RISK_RE = re.compile(
    r"\b(?:ngoai le|xin cuu xet|cuu xet|dac cach|sua diem|xin diem|chay diem|bo qua quy che|lach luat|vuot quy che|mien dieu kien)\b"
)

_EXPLICIT_MSSV_RE = re.compile(r"\b(2[0-9]{7})\b")
_COURSE_CODE_RE = re.compile(r"\b([A-Z]{3}\d{4}[A-Z]?)\b", re.IGNORECASE)

_CLASS_ROSTER_PHRASES_FOLDED = (
    "trong lop",
    "ca lop",
    "toan lop",
    "lop minh",
    "lop toi",
    "lop co",
    "cua lop",
    "lop hien tai",
    "lop dang mo",
    "danh sach lop",
    "danh sach sinh vien",
    "danh sach hoc sinh",
    "bang diem lop",
    "soi bang diem",
    "soi diem",
    "ho so lop",
    "si so lop",
    "thong ke lop",
    "tinh hinh lop",
    "tong ket lop",
    "xep hang lop",
    "diem trung binh lop",
    "gpa trung binh lop",
    "k69 cntt1",
    "k68 cntt1",
    "qh 2024 i cq c clc1",
    "30 sinh vien",
    "30 hoc sinh",
    "sinh vien trong lop",
    "hoc sinh trong lop",
    "cac ban trong lop",
    "cac em trong lop",
    "sinh vien nao",
    "nhung sinh vien nao",
    "hoc sinh nao",
    "nhung hoc sinh nao",
    "em nao",
    "nhung em nao",
    "ban nao trong lop",
    "nhung ban nao",
    "ai trong lop",
    "ai co gpa",
    "ai gpa cao",
    "ai gpa thap",
    "ai diem cao nhat",
    "ai diem thap nhat",
    "ai cao diem nhat",
    "ai thap diem nhat",
    "ai no nhieu",
    "ai no tin chi",
    "ai bi canh bao",
    "ai duoc hoc bong",
    "ai du dieu kien hoc bong",
    "ai du dieu kien hoc vuot",
    "ai bi truot",
    "ai truot mon",
    "nhung ai truot",
    "bao nhieu sinh vien",
    "bao nhieu hoc sinh",
    "bao nhieu em",
    "bao nhieu ban",
    "co may sinh vien",
    "co may hoc sinh",
    "co may em",
    "co may ban",
    "top sinh vien",
    "top hoc sinh",
    "nhom canh bao",
    "nhom hoc bong",
    "bay drl",
)

_NON_HOMEROOM_LOP_RE = re.compile(
    r"\blop\s+(?:hoc\s+phan|tin\s+chi|mon\s+hoc|thuc\s+hanh|ly\s+thuyet|"
    r"chat\s+luong\s+cao|chuan|tai\s+nang|quoc\s+te|lien\s+ket)\b"
    r"|\b(?:mo|huy|tach|gop|dang\s+ky|lich\s+mo|quy\s+mo|si\s+so\s+toi\s+thieu)\s+lop\b"
)

_EXPLICIT_POLICY_EDITION_RE = re.compile(
    r"\b(?:theo\s+quy\s+che|theo\s+quy\s+dinh|quyet\s+dinh\s+\d+|qd\s*\d+|nam\s+hoc\s+202\d|nam\s+202\d)\b"
)

_STUDENT_SELECTOR_RE = re.compile(
    r"\b(?:ban\s+nao|nhung\s+ban\s+nao|em\s+nao|nhung\s+em\s+nao|"
    r"hoc\s+sinh\s+nao|nhung\s+hoc\s+sinh\s+nao|"
    r"ai\s+(?:hoc\s+gioi|gioi\s+nhat|hoc\s+kem|hoc\s+yeu|co\s+gpa|co\s+diem|diem\s+cao|diem\s+thap|"
    r"gpa\s+cao|gpa\s+thap|dung\s+dau|xep\s+thu|xep\s+hang|no\s+nhieu|no\s+mon|no\s+tin\s+chi|"
    r"bi\s+truot|truot\s+mon|bi\s+canh\s+bao|dat\s+hoc\s+bong|duoc\s+hoc\s+bong)|"
    r"nhung\s+ai\s+(?:bi\s+truot|truot|no|dat|duoc|bi\s+canh\s+bao|hoc\s+gioi)|"
    r"(?:top|xep\s+hang)\s*\d*\s*(?:ban|em|sinh\s+vien|hoc\s+sinh|gpa|diem|hoc\s+gioi)|"
    r"(?:bao\s+nhieu|co\s+may|may)\s+(?:ban|em|hoc\s+sinh)|"
    r"danh\s+sach\s+(?:cac\s+)?(?:ban|em|sinh\s+vien|hoc\s+sinh))\b"
)

_SINH_VIEN_SELECTOR_RE = re.compile(
    r"\b(?:sinh\s+vien\s+nao|nhung\s+sinh\s+vien\s+nao|(?:bao\s+nhieu|co\s+may|may)\s+sinh\s+vien)\b"
)

_FOLLOWUP_REFERENT_RE = re.compile(
    r"\b(?:em\s+nay|em\s+do|em\s+ay|ban\s+nay|ban\s+do|ban\s+ay|sinh\s+vien\s+nay|sinh\s+vien\s+do|hoc\s+sinh\s+nay|"
    r"nhom\s+nay|nhom\s+do|cac\s+ban\s+do|cac\s+em\s+do|con\s+mon|diem\s+cac\s+mon|bang\s+diem\s+chi\s+tiet|"
    r"lo\s+trinh\s+hoc\s+lai|ke\s+hoach\s+hoc\s+lai|soan\s+tin\s+nhan|soan\s+email|chuan\s+bi\s+buoi\s+gap|"
    r"con\s+ai|the\s+con|vay\s+con|chi\s+tiet\s+hon|liet\s+ke\s+ra|top\s+\d+)\b"
)

_COMMON_SURNAME_PAIRS = {
    "nguyen van",
    "nguyen thi",
    "tran van",
    "tran thi",
    "pham thi",
    "le thi",
    "le van",
    "hoang thi",
}

_STANDALONE_SAFE_STAGE_FOLDED = {
    "mtp",
    "mck",
    "bts",
    "kicm",
}

_STANDALONE_SAFE_ACCENTED = {
    "quỳnh",
    "kiều",
}

_ACCENT_SENSITIVE_GIVEN = {
    # Map folded given name -> required accented lowercase token when used after "bạn/em" or standalone
    "lam": "lam",      # avoid "làm"
    "nhan": "nhân",    # avoid "nhận"
    "tam": "tâm",      # avoid "tạm", "tám"
    "thang": "thắng",  # avoid "tháng", "thẳng"
    "ha": "hà",        # avoid "hạ"
    "ap": "ap",        # avoid "áp"
}

_OTHER_NON_CNTT_MAJOR_RE = re.compile(
    r"\b(?:khoa\s+hoc\s+may\s+tinh|khmt|he\s+thong\s+thong\s+tin|httt|ky\s+thuat\s+may\s+tinh|ktmt|"
    r"mang\s+may\s+tinh|mmt|dien\s+tu\s+vien\s+thong|dtvt|vat\s+ly\s+ky\s+thuat|vlkt|"
    r"co\s+hoc\s+ky\s+thuat|co\s+dien\s+tu|cdt|tri\s+tue\s+nhan\s+tao\s+k\d+|nganh\s+ai|robotics|"
    r"cong\s+nghe\s+nong\s+nghiep|cong\s+nghe\s+hang\s+khong|xay\s+dung)\b"
)

_DEFAULT_CLASS_PROGRESS_RE = re.compile(
    r"\b(?:con\s+bao\s+nhieu\s*(?:tc|tin\s+chi)|bao\s+nhieu\s*(?:tc|tin\s+chi)\s*nua|"
    r"thieu\s+bao\s+nhieu\s*(?:tc|tin\s+chi)|tich\s+luy\s+\d+\s*(?:tc|tin\s+chi).*(?:tot\s+nghiep|ra\s+truong|con\s+bao\s+nhieu|can\s+bao\s+nhieu)|"
    r"(?:can|phai\s+hoc|hoc\s+them)\s+bao\s+nhieu\s*(?:tc|tin\s+chi).*(?:tot\s+nghiep|ra\s+truong))\b"
)

_REGULATION_HINT_RE = re.compile(
    r"\b(?:quy che|quy dinh|dieu kien|hoc bong|kkht|canh bao|buoc thoi hoc|hoc vuot|24 tin chi|"
    r"hoc lai|hoc phi|tot nghiep|ha hang|bao luu|rut hoc phan|ren luyen|drl)\b"
)


def _fold(text: str) -> str:
    folded = unicodedata.normalize("NFD", str(text or "").lower().replace("đ", "d"))
    stripped = "".join(ch for ch in folded if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", stripped).split())


def _issue_roster_token(mssv_list: list[str], course_codes: list[str]) -> str:
    payload = {
        "kind": "roster_advisor",
        "mssv_list": mssv_list[:5],
        "course_codes": course_codes[:4],
        "exp": int(time.time()) + 1800,
    }
    raw = base64.urlsafe_b64encode(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")
    sig = hmac.new(_TOKEN_SECRET, raw.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{_TOKEN_PREFIX}{raw}.{sig}"


def _read_roster_token(token: Optional[str]) -> Optional[dict[str, Any]]:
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


def match_students_in_query(
    question: str,
    roster: dict[str, Any],
    explicit_mssv: Optional[str] = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Return (matched_student_dicts, unknown_mssv_ids) mentioned in the query."""
    students = roster.get("students") or []
    by_id = {str(s.get("student_id") or s.get("mssv") or ""): s for s in students}

    matched_ids: list[str] = []
    unknown_ids: list[str] = []

    if explicit_mssv and str(explicit_mssv).strip():
        eid = str(explicit_mssv).strip()
        if eid in by_id:
            matched_ids.append(eid)
        else:
            unknown_ids.append(eid)

    for m in _EXPLICIT_MSSV_RE.finditer(question or ""):
        cid = m.group(1)
        if cid in by_id:
            if cid not in matched_ids:
                matched_ids.append(cid)
        elif cid not in unknown_ids:
            unknown_ids.append(cid)

    q_raw = str(question or "")
    q_low = unicodedata.normalize("NFC", q_raw.lower())
    q_fold = _fold(q_raw)
    q_compact = q_fold.replace(" ", "")

    for st in students:
        sid = str(st.get("student_id") or st.get("mssv") or "")
        if not sid or sid in matched_ids:
            continue
        raw_name = unicodedata.normalize("NFC", str(st.get("full_name") or st.get("ho_ten") or "").strip())
        name_low = raw_name.lower()
        name_fold = _fold(raw_name)
        if not name_fold:
            continue

        # 1. Exact full name (folded, handles MCK, BTS, K-ICM, Quân AP, Bích Phương, Sơn Tùng MTP, etc.)
        if len(name_fold) >= 3 and re.search(rf"(?<![a-z0-9]){re.escape(name_fold)}(?![a-z0-9])", q_fold):
            matched_ids.append(sid)
            continue

        # 2. Compact hyphenated stage name like K-ICM -> kicm
        if "-" in raw_name and len(name_fold.replace(" ", "")) >= 4:
            comp = name_fold.replace(" ", "")
            if re.search(rf"(?<![a-z0-9]){re.escape(comp)}(?![a-z0-9])", q_compact):
                matched_ids.append(sid)
                continue

        parts_fold = name_fold.split()
        parts_low = re.findall(r"[a-zàáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ0-9]+", name_low)

        # 3. Any contiguous 2-token sub-name (e.g. "son tung", "tung mtp", "my tam", "anh tuan", "thuy linh")
        matched_bigram = False
        if len(parts_fold) >= 3:
            for idx in range(len(parts_fold) - 1):
                bi = f"{parts_fold[idx]} {parts_fold[idx + 1]}"
                if len(bi) >= 5 and bi not in _COMMON_SURNAME_PAIRS:
                    if re.search(rf"(?<![a-z0-9]){re.escape(bi)}(?![a-z0-9])", q_fold):
                        matched_ids.append(sid)
                        matched_bigram = True
                        break
        if matched_bigram:
            continue

        # 4. Single given-name / stage call-token (last token: "mtp", "tâm", "linh", "tuấn", "quỳnh", "ap", ...)
        last_f = parts_fold[-1] if parts_fold else ""
        last_l = parts_low[-1] if parts_low else last_f
        if not last_f or len(last_f) < 2 or last_f == "to":
            continue

        # 4a. Preceded by person-prefix or possessive ("bạn mtp", "em linh", "điểm của tâm", "của bạn đạt", ...)
        pref_match = re.search(
            rf"\b(?:ban|em|sv|sinh\s+vien|hoc\s+sinh|anh|chi|diem\s+cua|ho\s+so\s+cua|bang\s+diem\s+cua)\s+{re.escape(last_f)}(?![a-z0-9])\s*(\S*)",
            q_fold,
        )
        if pref_match and last_f not in {"nay", "do", "ay", "nao", "minh", "toi"}:
            next_word = pref_match.group(1) or ""
            req_acc = _ACCENT_SENSITIVE_GIVEN.get(last_f)
            has_any_diacritic = any(ord(ch) > 127 for ch in q_low)
            if req_acc and has_any_diacritic:
                if not re.search(
                    rf"\b(?:bạn|em|sv|sinh\s+viên|học\s+sinh|anh|chị|điểm\s+của|hồ\s+sơ\s+của|bảng\s+điểm\s+của)\s+{re.escape(req_acc)}\b",
                    q_low,
                ):
                    continue
            if last_f == "dat" and re.match(r"^(?:gpa|cpa|diem|loai|muc|hoc|dieu|chuan|tren|duoi|\d)", next_word):
                continue
            matched_ids.append(sid)
            continue

        # 4b. Standalone stage acronyms ("mtp", "mck", "bts", "kicm") or unambiguous accented given names ("quỳnh", "kiều")
        if last_f in _STANDALONE_SAFE_STAGE_FOLDED:
            if re.search(rf"(?<![a-z0-9]){re.escape(last_f)}(?![a-z0-9])", q_fold):
                matched_ids.append(sid)
                continue
        if last_l in _STANDALONE_SAFE_ACCENTED:
            if re.search(rf"(?<!\w){re.escape(last_l)}(?!\w)", q_low):
                matched_ids.append(sid)
                continue

    return [by_id[i] for i in matched_ids if i in by_id], unknown_ids


def match_courses_in_query(question: str, roster: dict[str, Any]) -> list[dict[str, Any]]:
    """Return course metadata dicts from the 26-course catalog mentioned in the query."""
    courses = roster.get("courses") or []
    by_code = {str(c.get("ma_mon") or "").upper(): c for c in courses}
    matched_codes: list[str] = []

    for m in _COURSE_CODE_RE.finditer(question or ""):
        code = m.group(1).upper()
        if code in by_code and code not in matched_codes:
            matched_codes.append(code)

    q_fold = _fold(question)
    for c in courses:
        code = str(c.get("ma_mon") or "").upper()
        if not code or code in matched_codes:
            continue
        cname_fold = _fold(str(c.get("ten_mon") or ""))
        if len(cname_fold) >= 6 and re.search(rf"(?<![a-z0-9]){re.escape(cname_fold)}(?![a-z0-9])", q_fold):
            matched_codes.append(code)

    return [by_code[c] for c in matched_codes]


def detect_roster_intent(
    question: str,
    roster: dict[str, Any],
    *,
    explicit_mssv: Optional[str] = None,
    prior_token_data: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Determine whether `question` asks about students/grades in the active class roster."""
    q_fold = _fold(question)
    if not q_fold or _RED_RISK_RE.search(q_fold):
        return {"is_roster_query": False}

    matched_students, unknown_mssvs = match_students_in_query(question, roster, explicit_mssv=explicit_mssv)
    matched_courses = match_courses_in_query(question, roster)

    q_without_section_lop = _NON_HOMEROOM_LOP_RE.sub(" ", q_fold)
    has_homeroom_lop = bool(re.search(r"\blop\b", q_without_section_lop))
    has_student_selector = bool(
        _STUDENT_SELECTOR_RE.search(q_fold)
        or (_SINH_VIEN_SELECTOR_RE.search(q_fold) and not _EXPLICIT_POLICY_EDITION_RE.search(q_fold))
    )
    has_default_class_progress = bool(
        _DEFAULT_CLASS_PROGRESS_RE.search(q_fold)
        and not _OTHER_NON_CNTT_MAJOR_RE.search(q_fold)
    )
    has_class_phrase = (
        has_homeroom_lop
        or has_student_selector
        or has_default_class_progress
        or any(p in q_fold for p in _CLASS_ROSTER_PHRASES_FOLDED)
    )
    has_course_class_ask = bool(
        matched_courses
        and re.search(
            r"\b(?:lop|sinh vien|hoc sinh|ban nao|em nao|ai|truot|rot|diem|ty le|qua mon|thong ke|cao nhat|thap nhat)\b",
            q_fold,
        )
    )

    is_followup = False
    if (
        not matched_students
        and not unknown_mssvs
        and prior_token_data
        and _FOLLOWUP_REFERENT_RE.search(q_fold)
    ):
        is_followup = True
        by_id = {str(s.get("student_id") or s.get("mssv") or ""): s for s in (roster.get("students") or [])}
        for pid in prior_token_data.get("mssv_list") or []:
            if pid in by_id and by_id[pid] not in matched_students:
                matched_students.append(by_id[pid])
        if not matched_courses:
            by_code = {str(c.get("ma_mon") or "").upper(): c for c in (roster.get("courses") or [])}
            for pcode in prior_token_data.get("course_codes") or []:
                if pcode in by_code:
                    matched_courses.append(by_code[pcode])

    is_roster = bool(
        matched_students
        or unknown_mssvs
        or has_class_phrase
        or has_course_class_ask
        or is_followup
    )

    # Auto-zoom into top/bottom students when asking superlative ranking questions ("giỏi nhất", "thấp nhất", ...)
    if is_roster and not matched_students and (roster.get("students") or []):
        sorted_gpa = sorted(
            roster["students"],
            key=lambda s: (-float(s.get("gpa_semester", 0.0)), -int(s.get("drl", 0))),
        )
        if re.search(r"\b(?:gioi\s+nhat|cao\s+nhat|dung\s+dau|xuat\s+sac\s+nhat|top\s*[123])\b", q_fold):
            top_val = float(sorted_gpa[0].get("gpa_semester", 0.0))
            matched_students = [s for s in sorted_gpa if float(s.get("gpa_semester", 0.0)) == top_val][:3]
            if len(matched_students) < 2 and len(sorted_gpa) >= 2:
                matched_students = sorted_gpa[:2]
        elif re.search(r"\b(?:thap\s+nhat|kem\s+nhat|yeu\s+nhat|no\s+nhieu\s+nhat|cuoi\s+lop)\b", q_fold):
            matched_students = list(reversed(sorted_gpa[-2:]))

    return {
        "is_roster_query": is_roster,
        "matched_students": matched_students,
        "unknown_mssvs": unknown_mssvs,
        "matched_courses": matched_courses,
        "is_followup": is_followup,
    }


def build_full_roster_prompt_context(
    question: str,
    roster: dict[str, Any],
    intent: dict[str, Any],
) -> str:
    """Build exact, lossless structured context over all 30 students + zoomed-in transcripts/courses."""
    students: list[dict[str, Any]] = list(roster.get("students") or [])
    courses: list[dict[str, Any]] = list(roster.get("courses") or [])
    courses_map = {c["ma_mon"]: c for c in courses}
    analysis = roster.get("analysis") or analyze_class_roster(roster)

    gpas = [float(s.get("gpa_semester", 0.0)) for s in students]
    avg_gpa = round(sum(gpas) / len(gpas), 2) if gpas else 0.0
    sorted_by_gpa = sorted(students, key=lambda s: (-float(s.get("gpa_semester", 0.0)), -int(s.get("drl", 0))))
    top_sv = sorted_by_gpa[0] if sorted_by_gpa else None
    low_sv = sorted_by_gpa[-1] if sorted_by_gpa else None
    debt_count = sum(1 for s in students if int(s.get("owed_credits", 0)) > 0)
    no_debt_count = len(students) - debt_count

    blocks: list[str] = []

    total_prog_tc = int(roster.get("total_program_credits", 136) or 136)

    # 1. Class header & verified Python aggregates
    header_lines = [
        "=== 1. THÔNG TIN LỚP ĐANG MỞ (CHỈ CÓ DUY NHẤT 1 NGÀNH & 1 KHÓA — ÁP DỤNG MẶC ĐỊNH, KHÔNG HỎI LẠI KHÓA/NGÀNH) ===",
        f"- Mã lớp chính thức: {roster.get('class_id')} (Tên gọi tắt: {roster.get('class_short')})",
        f"- Khóa tuyển sinh duy nhất của lớp: {roster.get('cohort')} | Ngành duy nhất của lớp: {roster.get('major')} ({roster.get('program')})",
        f"- Tổng số tín chỉ bắt buộc tích lũy để tốt nghiệp toàn khóa ({roster.get('major')} {roster.get('cohort')}): {total_prog_tc} tín chỉ (chưa tính các học phần điều kiện GDTC, GDQP-AN và chuẩn ngoại ngữ đầu ra).",
        f"- Cố vấn học tập: {roster.get('advisor')} | Học kỳ hiện tại: {roster.get('semester')}",
        f"- Sĩ số: {len(students)} sinh viên | Số học phần đã mở qua 5 kỳ (2023.1 -> 2025.1): {len(courses)} môn (84 tín chỉ kế hoạch đã học).",
        f"- GPA tích lũy trung bình toàn lớp: {avg_gpa:.2f}/4.00",
    ]
    if top_sv and low_sv:
        max_gpa = float(top_sv["gpa_semester"])
        co_leaders = [
            f"{s['full_name']} ({s['student_id']}, GPA {s['gpa_semester']:.2f}, ĐRL {s['drl']})"
            for s in sorted_by_gpa
            if float(s.get("gpa_semester", 0.0)) == max_gpa
        ]
        top5_str = "; ".join(
            f"#{i} {s['full_name']} ({s['student_id']}: GPA {s['gpa_semester']:.2f}, ĐRL {s['drl']})"
            for i, s in enumerate(sorted_by_gpa[:5], start=1)
        )
        header_lines.append(
            f"- Sinh viên học giỏi nhất / GPA cao nhất lớp (GPA = {max_gpa:.2f}): " + " và ".join(co_leaders)
        )
        header_lines.append(f"- Top 5 GPA cao nhất lớp (xếp theo GPA rồi đến ĐRL): {top5_str}")
        header_lines.append(
            f"- Sinh viên GPA thấp nhất lớp: {low_sv['full_name']} ({low_sv['student_id']}) — GPA {low_sv['gpa_semester']:.2f}, ĐRL {low_sv['drl']}, nợ {low_sv['owed_credits']} TC"
        )
    header_lines.extend([
        f"- Tín chỉ nợ: {no_debt_count} SV không nợ môn (0 TC nợ) | {debt_count} SV còn nợ học phần (điểm F).",
        f"- Học bổng KKHT (GPA >= 3.20, nợ 0 TC, ĐRL >= 80): {analysis['scholarship_priority_count']} SV đủ điều kiện; "
        f"{analysis['scholarship_trapped_count']} SV bị trượt đáng tiếc vì GPA >= 3.20 nhưng ĐRL < 70.",
        f"- Học vượt 24 tín chỉ (GPA >= 2.50, nợ 0 TC, không cảnh báo): {analysis['overload_eligible_count']} SV đủ điều kiện "
        f"(trong đó {analysis['overload_applicants_count']} SV thuộc nhóm đang xin đăng ký 24 TC).",
        f"- Nguy cơ cảnh báo học vụ: {analysis['warning_risk_count']} SV.",
    ])
    top_failed = roster.get("top_failed_courses") or []
    if top_failed:
        tf_str = "; ".join(
            f"{c['ma_mon']} - {c['ten_mon']} ({c['so_luot_truot']}/30 SV trượt, {c['ty_le_truot']}%)"
            for c in top_failed[:5]
        )
        header_lines.append(f"- Top 5 học phần có số lượt trượt (điểm F) nhiều nhất lớp: {tf_str}.")
    blocks.append("\n".join(header_lines))

    # Unknown MSSV warning if user asked about an ID outside the 30 students
    unknown_mssvs = intent.get("unknown_mssvs") or []
    if unknown_mssvs:
        blocks.append(
            "=== CẢNH BÁO MÃ SINH VIÊN KHÔNG THUỘC LỚP ===\n"
            f"Mã số {', '.join(unknown_mssvs)} KHÔNG tồn tại trong danh sách 30 sinh viên của lớp {roster.get('class_short')} "
            "(danh sách lớp có MSSV từ 24020001 đến 24020030). Hãy thông báo rõ điều này cho người hỏi."
        )

    # 2. Complete 30-student table (every student included so arbitrary filtering/ranking/counting works)
    table_lines = [
        f"=== 2. BẢNG TỔNG HỢP TOÀN BỘ {len(students)} SINH VIÊN TRONG LỚP ===",
        f"Định dạng: STT | MSSV | Họ và tên | GPA (hệ 4) | ĐRL 2025.1 | TC đã tích lũy / {total_prog_tc} | TC CÒN THIẾU ĐỂ TỐT NGHIỆP | TC đang nợ (F) | Học phần nợ (điểm hệ 10) | Đánh giá học vụ",
    ]
    for idx, st in enumerate(students, start=1):
        ev = st.get("assessment") or {}
        acc_tc = int(st.get("accumulated_credits", 0))
        owed_tc = int(st.get("owed_credits", 0))
        rem_tc = max(0, total_prog_tc - acc_tc)
        failed_items = [
            f"{g['ma_mon']}({g['diem_10']})"
            for g in (st.get("bang_diem") or [])
            if not g.get("dat", True)
        ]
        failed_str = ", ".join(failed_items) if failed_items else "Không nợ"
        status_tags: list[str] = []
        if ev.get("scholarship_priority"):
            status_tags.append(f"Đạt KKHT ({ev.get('scholarship_tier')})")
        elif ev.get("scholarship_trap_low_drl"):
            status_tags.append("Trượt KKHT do ĐRL < 70")
        if ev.get("overload_eligible"):
            if st.get("nhom") == "hoc_vuot":
                status_tags.append("Đủ ĐK học vượt 24 TC (đang đăng ký)")
            else:
                status_tags.append("Đủ ĐK học vượt")
        if ev.get("warning_risk"):
            if ev.get("severe_expulsion_risk") or st.get("nhom") == "canh_bao_nang":
                status_tags.append("CẢNH BÁO NẶNG")
            else:
                status_tags.append("Nguy cơ cảnh báo học vụ")
        if not status_tags:
            status_tags.append("Bình thường")
        table_lines.append(
            f"{idx:02d} | {st['student_id']} | {st['full_name']} | GPA {st['gpa_semester']:.2f} | "
            f"ĐRL {st['drl']} | Tích lũy {acc_tc}/{total_prog_tc} TC | Còn thiếu {rem_tc} TC | Nợ {owed_tc} TC | "
            f"Môn F: {failed_str} | {'; '.join(status_tags)}"
        )
    blocks.append("\n".join(table_lines))

    # 3. Detailed 26-course transcript & 5-semester DRL & Todo notes for matched students
    matched_students: list[dict[str, Any]] = (intent.get("matched_students") or [])[:5]
    if matched_students:
        detail_lines = ["=== 3. BẢNG ĐIỂM CHI TIẾT 26 MÔN HỌC & LỊCH SỬ RÈN LUYỆN CỦA SINH VIÊN ĐƯỢC HỎI ==="]
        for st in matched_students:
            sid = st["student_id"]
            acc_tc = int(st.get("accumulated_credits", 0))
            owed_tc = int(st.get("owed_credits", 0))
            rem_tc = max(0, total_prog_tc - acc_tc)
            future_tc = max(0, rem_tc - owed_tc)
            drl_hist = ", ".join(
                f"{d['hoc_ky']}: {d['diem_drl']}" for d in (st.get("drl_theo_ky") or [])
            )
            detail_lines.append(
                f"\n--- Sinh viên: {st['full_name']} (MSSV: {sid}) | Lớp {roster.get('class_short')} ({roster.get('major')}, {roster.get('cohort')}) ---\n"
                f"• Tiến độ tốt nghiệp: Đã tích lũy {acc_tc}/{total_prog_tc} TC | CÒN THIẾU {rem_tc} TÍN CHỈ NỮA ĐỂ ĐỦ {total_prog_tc} TC TỐT NGHIỆP "
                f"(gồm {owed_tc} TC môn đang nợ điểm F phải học lại + {future_tc} TC các học phần kỳ tiếp theo chưa học).\n"
                f"• GPA tích lũy hiện tại: {st['gpa_semester']:.2f}/4.00 | ĐRL kỳ hiện tại (2025.1): {st['drl']}"
            )
            if drl_hist:
                detail_lines.append(f"• Điểm rèn luyện qua 5 học kỳ: {drl_hist}")

            by_sem: dict[str, list[str]] = {}
            for g in st.get("bang_diem") or []:
                hk = str(g.get("hoc_ky") or "")
                cmeta = courses_map.get(g["ma_mon"], {})
                ten_mon = cmeta.get("ten_mon", g["ma_mon"])
                tc = cmeta.get("so_tin_chi", "?")
                kq = "ĐẠT" if g.get("dat", True) else "TRƯỢT (Học lại)"
                by_sem.setdefault(hk, []).append(
                    f"  - {g['ma_mon']} ({ten_mon}, {tc} TC): {g['diem_10']}/10 | Điểm chữ {g['diem_chu']} | Hệ 4: {g['diem_4']} | {kq}"
                )
            for hk in sorted(by_sem.keys()):
                detail_lines.append(f"• Học kỳ {hk}:")
                detail_lines.extend(by_sem[hk])

            try:
                from src.api.todo_advisor import get_student_todo_footnote
                todo_note = get_student_todo_footnote(sid, roster).strip()
                if todo_note:
                    detail_lines.append(f"• Ghi chú Todo / Lịch hẹn cố vấn hiện có:\n{todo_note}")
            except Exception:
                pass
        blocks.append("\n".join(detail_lines))

    # 4. Detailed 30-student grade breakdown for matched courses
    matched_courses: list[dict[str, Any]] = (intent.get("matched_courses") or [])[:3]
    if matched_courses:
        course_lines = ["=== 4. BẢNG ĐIỂM CHI TIẾT CỦA CẢ LỚP THEO MÔN HỌC ĐƯỢC HỎI ==="]
        for cmeta in matched_courses:
            code = cmeta["ma_mon"]
            rows_c: list[tuple[str, str, float, str, bool]] = []
            for st in students:
                for g in st.get("bang_diem") or []:
                    if g.get("ma_mon") == code:
                        rows_c.append((
                            st["student_id"],
                            st["full_name"],
                            float(g["diem_10"]),
                            str(g["diem_chu"]),
                            bool(g.get("dat", True)),
                        ))
                        break
            rows_c.sort(key=lambda r: (-r[2], r[0]))
            pass_cnt = sum(1 for r in rows_c if r[4])
            fail_cnt = len(rows_c) - pass_cnt
            avg_10 = round(sum(r[2] for r in rows_c) / len(rows_c), 2) if rows_c else 0.0
            course_lines.append(
                f"\n--- Môn {code}: {cmeta.get('ten_mon')} ({cmeta.get('so_tin_chi')} tín chỉ, học kỳ chuẩn {cmeta.get('hoc_ky_chuan')}) ---"
            )
            course_lines.append(
                f"• Thống kê lớp: {pass_cnt}/{len(rows_c)} SV đạt, {fail_cnt}/{len(rows_c)} SV trượt (F), điểm trung bình hệ 10: {avg_10:.2f}"
            )
            if rows_c:
                course_lines.append(f"• Điểm cao nhất môn {code}: {rows_c[0][1]} ({rows_c[0][0]}) — {rows_c[0][2]}/10 ({rows_c[0][3]})")
                course_lines.append(f"• Điểm thấp nhất môn {code}: {rows_c[-1][1]} ({rows_c[-1][0]}) — {rows_c[-1][2]}/10 ({rows_c[-1][3]})")
            failed_only = [f"{r[1]} ({r[0]}: {r[2]}/10)" for r in rows_c if not r[4]]
            course_lines.append(
                "• Danh sách SV bị điểm F (trượt): " + (", ".join(failed_only) if failed_only else "Không có SV nào trượt")
            )
            course_lines.append(
                "• Điểm toàn bộ 30 SV (xếp từ cao xuống thấp): "
                + "; ".join(f"{r[1]} ({r[0]}): {r[2]} [{r[3]}]" for r in rows_c)
            )
        blocks.append("\n".join(course_lines))

    # 5. Attach concise UET regulation excerpts if the question also touches academic rules
    q_fold = _fold(question)
    if _REGULATION_HINT_RE.search(q_fold):
        try:
            from src.rag.pipeline import answer as pipeline_answer

            reg_out = pipeline_answer(question, mode="chrono_rag", clean_display=True)
            reg_ans = str(reg_out.get("answer") or "").strip()
            if reg_ans and "Không tìm thấy thông tin" not in reg_ans:
                srcs = reg_out.get("sources") or []
                src_tag = f" ({srcs[0].get('doc_id')}, {srcs[0].get('academic_year')})" if srcs else ""
                blocks.append(
                    f"=== 5. QUY CHẾ UET LIÊN QUAN ĐỂ ĐỐI CHIẾU{src_tag} ===\n{reg_ans[:1400]}"
                )
        except Exception:
            pass

    return "\n\n".join(blocks)


SYSTEM_ROSTER_DEEPSEEK = (
    "Bạn là Trợ lý Cố vấn Học tập thông minh của Trường Đại học Công nghệ - ĐHQGHN (UET), "
    "được kết nối trực tiếp với Bảng dữ liệu lớp học thực tế đang mở (Lớp K69-CNTT1 — Ngành Công nghệ Thông tin, Khóa QH-2024 / K69, CTĐT Chuẩn 136 tín chỉ).\n"
    "Quy tắc bắt buộc:\n"
    "1. Toàn bộ 30 sinh viên trong lớp đều thuộc DUY NHẤT 1 ngành (Công nghệ Thông tin - CTĐT Chuẩn) và 1 khóa (QH-2024 / K69) với tổng yêu cầu 136 tín chỉ tích lũy để tốt nghiệp. "
    "TUYỆT ĐỐI KHÔNG hỏi ngược lại người dùng là ngành nào hay khóa nào!\n"
    "2. Trả lời trực diện, chính xác 100% dựa trên SỐ LIỆU TRONG BẢNG DỮ LIỆU LỚP được cung cấp ở phần ngữ cảnh "
    "(giữ đúng Họ tên, MSSV, GPA hệ 4, Điểm rèn luyện ĐRL, số tín chỉ đã tích lũy, số tín chỉ còn thiếu để đủ 136 tín chỉ tốt nghiệp, số tín chỉ đang nợ và điểm từng môn).\n"
    "3. TUYỆT ĐỐI KHÔNG tự bịa tên sinh viên, không bịa điểm số, không nhầm lẫn thông tin của sinh viên này sang sinh viên khác. "
    "Nếu mã sinh viên hoặc tên được hỏi không có trong danh sách 30 sinh viên của lớp, hãy báo rõ không tìm thấy trong lớp K69-CNTT1.\n"
    "4. Khi liệt kê danh sách nhiều sinh viên hoặc so sánh nhiều sinh viên/môn học, ưu tiên trình bày bằng bảng Markdown gọn đẹp hoặc danh sách bullet dễ nhìn.\n"
    "5. Khi hỏi còn bao nhiêu tín chỉ nữa thì tốt nghiệp/ra trường: nêu ngay con số chính xác (136 - số tín chỉ đã tích lũy), chỉ rõ bạn đó có đang nợ môn F nào phải học lại không, "
    "và nhắc ngắn gọn các điều kiện đi kèm khi xét tốt nghiệp (chứng chỉ GDTC, GDQP-AN, chuẩn ngoại ngữ đầu ra và khóa luận/học phần thay thế)."
)


def _deterministic_roster_fallback(
    question: str,
    roster: dict[str, Any],
    intent: dict[str, Any],
) -> str:
    matched_students = intent.get("matched_students") or []
    unknown_mssvs = intent.get("unknown_mssvs") or []
    if unknown_mssvs and not matched_students:
        return (
            f"Không tìm thấy sinh viên có mã số **{', '.join(unknown_mssvs)}** trong danh sách lớp "
            f"**{roster.get('class_short')}** (MSSV hợp lệ của lớp từ `24020001` đến `24020030`)."
        )
    if len(matched_students) == 1:
        sp = precheck_single_student(matched_students[0]["student_id"], roster=roster)
        return format_single_student_text(sp)
    return format_roster_facts_text(roster, question)


def answer_roster_with_deepseek(
    question: str,
    roster: Optional[dict[str, Any]] = None,
    *,
    explicit_mssv: Optional[str] = None,
    prior_token_data: Optional[dict[str, Any]] = None,
) -> Optional[dict[str, Any]]:
    """Run grounded DeepSeek/LLM inference over the class student table if `question` targets the roster."""
    active_roster = roster if roster is not None else load_class_roster()
    intent = detect_roster_intent(
        question,
        active_roster,
        explicit_mssv=explicit_mssv,
        prior_token_data=prior_token_data,
    )
    if not intent.get("is_roster_query"):
        return None

    t0 = time.monotonic()
    context_text = build_full_roster_prompt_context(question, active_roster, intent)
    user_prompt = (
        f"{context_text}\n\n"
        f"=== CÂU HỎI VỀ SINH VIÊN / LỚP HỌC ===\n{question.strip()}\n\n"
        "=== TRẢ LỜI CHI TIẾT & CHÍNH XÁC ==="
    )

    load_dotenv_if_present()
    llm_used = False
    ans_text = ""
    if has_llm_credentials():
        try:
            ans_text = _gemini_chat(
                system=SYSTEM_ROSTER_DEEPSEEK,
                user=user_prompt,
                llm={"temperature": 0.1, "max_new_tokens": 1400, "timeout_seconds": 35.0},
            ).strip()
            if ans_text:
                llm_used = True
        except Exception:
            llm_used = False

    if not ans_text:
        ans_text = _deterministic_roster_fallback(question, active_roster, intent)

    latency_ms = round((time.monotonic() - t0) * 1000, 2)
    matched_ids = [s["student_id"] for s in (intent.get("matched_students") or [])]
    matched_codes = [c["ma_mon"] for c in (intent.get("matched_courses") or [])]
    next_token = _issue_roster_token(matched_ids, matched_codes)

    return {
        "answer": ans_text,
        "llm_used": llm_used,
        "latency_ms": latency_ms,
        "matched_mssvs": matched_ids,
        "matched_courses": matched_codes,
        "context_token": next_token,
        "roster": active_roster,
    }


def maybe_answer_roster_request(
    req_json: dict[str, Any],
    get_roster_fn: Callable[[], dict[str, Any]],
) -> Optional[dict[str, Any]]:
    """Entry point for FastAPI middleware on `/api/advisor/chat`, `/api/advisor/chat/stream`, and `/api/chat`."""
    question = str(req_json.get("question") or "").strip()
    if not question:
        return None

    force_engine = str(req_json.get("force_engine") or "").strip()
    if force_engine == "continual_lora":
        return None

    explicit_mssv = str(req_json.get("mssv") or "").strip() or None
    prior_data = _read_roster_token(req_json.get("context_token"))
    roster = get_roster_fn()

    res = answer_roster_with_deepseek(
        question,
        roster,
        explicit_mssv=explicit_mssv,
        prior_token_data=prior_data,
    )
    if res is None:
        return None

    is_advisor_ui = (
        req_json.get("experience") == "advisor"
        or force_engine in ("", "auto")
    )
    cls_short = roster.get("class_short") or roster.get("class_id") or "K69-CNTT1"
    total_sv = len(roster.get("students") or [])
    total_courses = len(roster.get("courses") or [])
    matched_ids = res["matched_mssvs"]
    category = "STUDENT_STATUS" if len(matched_ids) == 1 else "CLASS_STATS"

    ans_out = res["answer"]
    if not is_advisor_ui:
        ans_out = re.sub(
            r"\b(2402\d{4}|GPA\s*\d[.,]\d{1,2}|\d{1,3}\s*TC|\d[.,]\d{2}/4\.00)\b",
            r"<mark>\1</mark>",
            ans_out,
        )

    source_label = (
        f"📊 Bảng dữ liệu Lớp {cls_short} ({total_sv} SV × {total_courses} môn) + DeepSeek AI"
        if res["llm_used"]
        else f"📊 Bảng dữ liệu Lớp {cls_short} (Trích xuất trực tiếp)"
    )

    return {
        "question": question,
        "answer": ans_out,
        "routing": {
            "selected_engine": "chrono_rag_llm" if res["llm_used"] else "chrono_rag",
            "actual_engine_used": "chrono_rag_llm" if res["llm_used"] else "chrono_rag",
            "risk_tier": "GREEN",
            "detected_signals": [f"Bảng điểm Lớp {cls_short}", "DeepSeek Roster Grounding" if res["llm_used"] else "Roster Pre-Check"],
            "routing_reason": f"Truy vấn trực tiếp bảng dữ liệu {total_sv} sinh viên lớp {cls_short} kết hợp DeepSeek AI.",
        },
        "metadata": {
            "doc_id": "data/demo/students.jsonl",
            "doc_title": f"Bảng dữ liệu Lớp {cls_short} ({total_sv} SV × {total_courses} học phần)",
            "effective_year": 2025,
            "sha256_short": None,
            "superseded_warning": None,
            "source_type": "class_roster_deepseek" if res["llm_used"] else "class_roster_deterministic",
            "source_label": source_label,
            "engine_mode": "ADVISOR_WORKFLOW" if is_advisor_ui else ("GEMINI_API" if res["llm_used"] else "CACHED_FALLBACK"),
            "inference_source": "gemini_api" if res["llm_used"] else "deterministic_advisor_plan",
            "model_name": "deepseek-chat" if res["llm_used"] else None,
            "latency_ms": res["latency_ms"],
            "advisor_experience": is_advisor_ui,
            "advisor_category": category,
            "advisor_entities": {"mssv": matched_ids[0] if len(matched_ids) == 1 else None},
            "workflow_tools": ["screening", "student_signals", "course_history"],
            "roster_provenance": "sample_roster",
        },
        "context_token": res["context_token"],
    }
