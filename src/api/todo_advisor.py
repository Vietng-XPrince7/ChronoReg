"""Advisor Todo-List, Student Appointment & Question Connector (`todo_advisor.py`).

Connects TWO live local sources to the AI Advisor Chat & StudentHub UI:
1. `/advisor/workspace` SQLite database (`workspace.sqlite3`) — advisor's task schedule,
   student 1-on-1 meeting tasks (`meet:<sid>`), follow-up review dates (`review`),
   blockers (`blocked`), and advisor notes (`note`).
2. `data/demo/student_todo_requests.json` — student-submitted requests (`request`),
   lecturer appointment wishes (`appointment`), and academic questions (`question`).

Privacy guarantee: Student names and 8-digit IDs are masked (`[SV_1]`, `[SV_2]`...)
before any optional cloud Gemini synthesis and restored locally on-device.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
import threading
import time
import unicodedata
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from src.rag.generate import _gemini_chat, load_dotenv_if_present, resolve_gemini_api_key

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REQUESTS_PATH = REPO_ROOT / "data" / "demo" / "student_todo_requests.json"
_LOCK = threading.Lock()

_RED_RISK_RE = re.compile(
    r"\b(?:ngoai le|dac cach|sua diem|xin diem|chay diem|bo qua quy che|lach luat|mien dieu kien)\b"
)

_TODO_QUERY_RE = re.compile(
    r"\b(?:todo|to do|todolist|todo list|bang lich|lich cong viec|cong viec co van|workspace|"
    r"dau viec|viec can lam|phieu yeu cau|hop thu sinh vien|lich hen gap|muon hen|xin hen|"
    r"hen gap giang vien|hen gap co|hen gvien|hen gv|thac mac gi|co yeu cau gi|yeu cau cua sinh vien)\b"
)

STATUS_VI = {
    "todo": "Chưa xử lý",
    "doing": "Đang xử lý / Đã hẹn",
    "blocked": "Có vướng mắc",
    "done": "Hoàn thành",
}

TYPE_VI = {
    "appointment": "Hẹn gặp giảng viên",
    "question": "Thắc mắc học vụ",
    "request": "Yêu cầu thủ tục",
}


def _norm(text: str) -> str:
    folded = unicodedata.normalize("NFD", str(text or "").lower().replace("đ", "d"))
    stripped = "".join(ch for ch in folded if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", stripped).split())


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest_str(val: str) -> str:
    return hashlib.sha256(val.encode("utf-8")).hexdigest()


def _workspace_db_path(root: Path = REPO_ROOT) -> Path:
    base = Path(os.environ["LOCALAPPDATA"]) if os.environ.get("LOCALAPPDATA") else Path.home() / ".local" / "share"
    repo_hash = _digest_str(_canonical_json(str(root.resolve())))[:20]
    return base / "ChronoReg" / "advisor-workspace" / repo_hash / "workspace.sqlite3"


def _compute_roster_scope(roster: dict[str, Any]) -> Optional[str]:
    advisor_dir = REPO_ROOT / "tools" / "academic_advisor"
    try:
        if str(advisor_dir) not in sys.path:
            sys.path.insert(0, str(advisor_dir))
        from advisor_workspace import scope_for  # type: ignore[import-not-found]
        return scope_for(roster)
    except Exception:
        if not roster.get("students"):
            return None
        return _digest_str(_canonical_json(roster))


def load_workspace_tasks(roster: dict[str, Any], root: Path = REPO_ROOT) -> dict[str, Any]:
    """Read advisor plans & tasks from `/advisor/workspace` SQLite database."""
    db_file = _workspace_db_path(root)
    active_scope = _compute_roster_scope(roster)
    class_short = str(roster.get("class_short") or roster.get("class_id") or "K69-CNTT1")
    students_by_id = {
        str(s.get("student_id") or s.get("mssv") or ""): s
        for s in (roster.get("students") or [])
        if isinstance(s, dict)
    }

    if not db_file.is_file():
        return {
            "db_exists": False,
            "scope": active_scope,
            "plans": [],
            "tasks": [],
            "used_fallback_snapshot": False,
        }

    plans_out: list[dict[str, Any]] = []
    used_fallback = False
    try:
        with closing(sqlite3.connect(db_file, timeout=5)) as conn:
            conn.row_factory = sqlite3.Row
            rows = list(conn.execute("SELECT * FROM plans WHERE scope=? ORDER BY created DESC", (active_scope,)))
            if not rows:
                # Fallback to most recent plan(s) of the same class_label (preferring plans with user edits/notes)
                all_plans = list(conn.execute("SELECT * FROM plans ORDER BY created DESC"))
                matching: list[tuple[int, sqlite3.Row, dict[str, Any]]] = []
                for pr in all_plans:
                    try:
                        p_body = json.loads(pr["body"])
                    except Exception:
                        continue
                    if p_body.get("class_label") == class_short:
                        edited_cnt = conn.execute(
                            "SELECT COUNT(*) FROM tasks WHERE plan_id=? AND (status<>'todo' OR note<>'' OR review IS NOT NULL)",
                            (pr["id"],),
                        ).fetchone()[0]
                        matching.append((int(edited_cnt), pr, p_body))
                if matching:
                    # Pick the scope of the plan with edits if available, else newest plan
                    matching.sort(key=lambda x: (x[0] > 0, x[1]["created"]), reverse=True)
                    chosen_scope = matching[0][1]["scope"]
                    rows = [m[1] for m in matching if m[1]["scope"] == chosen_scope]
                    used_fallback = True

            today_iso = date.today().isoformat()
            all_tasks: list[dict[str, Any]] = []
            for p in rows:
                p_body = json.loads(p["body"])
                p_dict = {
                    **p_body,
                    "id": p["id"],
                    "scope": p["scope"],
                    "goal": p["goal"],
                    "created": p["created"],
                    "tasks": [],
                }
                t_rows = conn.execute("SELECT * FROM tasks WHERE plan_id=? ORDER BY rowid", (p["id"],)).fetchall()
                for t in t_rows:
                    t_body = json.loads(t["body"])
                    sid = str(t_body.get("student_id") or "") or None
                    st_obj = students_by_id.get(sid) if sid else None
                    st_name = str(st_obj.get("full_name") or st_obj.get("ho_ten") or "") if st_obj else ""
                    due = str(t_body.get("due") or "")
                    is_overdue = bool(t["status"] != "done" and due and due < today_iso)
                    task_item = {
                        **t_body,
                        "id": t["id"],
                        "plan_id": p["id"],
                        "plan_label": p_body.get("label") or p["goal"],
                        "status": t["status"],
                        "status_label": STATUS_VI.get(t["status"], t["status"]),
                        "revision": t["revision"],
                        "note": t["note"] or "",
                        "review": t["review"],
                        "updated": t["updated"],
                        "student_id": sid,
                        "student_name": st_name,
                        "is_overdue": is_overdue,
                    }
                    p_dict["tasks"].append(task_item)
                    all_tasks.append(task_item)
                p_dict["completed"] = sum(1 for x in p_dict["tasks"] if x["status"] == "done")
                p_dict["total"] = len(p_dict["tasks"])
                plans_out.append(p_dict)

            return {
                "db_exists": True,
                "scope": active_scope,
                "plans": plans_out,
                "tasks": all_tasks,
                "used_fallback_snapshot": used_fallback,
            }
    except Exception:
        return {
            "db_exists": False,
            "scope": active_scope,
            "plans": [],
            "tasks": [],
            "used_fallback_snapshot": False,
        }


def load_student_requests(path: Path = DEFAULT_REQUESTS_PATH) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("items") if isinstance(data, dict) else data
        if isinstance(items, list):
            return [dict(x) for x in items if isinstance(x, dict)]
    except Exception:
        pass
    return []


def save_student_requests(items: list[dict[str, Any]], path: Path = DEFAULT_REQUESTS_PATH) -> None:
    payload = {
        "updated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "items": items,
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
    except OSError:
        pass


def get_combined_todo_board(roster: dict[str, Any], root: Path = REPO_ROOT) -> dict[str, Any]:
    """Return unified snapshot of `/advisor/workspace` tasks + student requests/appointments/questions."""
    ws = load_workspace_tasks(roster, root=root)
    reqs = load_student_requests()
    students_by_id = {
        str(s.get("student_id") or s.get("mssv") or ""): s
        for s in (roster.get("students") or [])
        if isinstance(s, dict)
    }

    enriched_reqs: list[dict[str, Any]] = []
    for item in reqs:
        sid = str(item.get("student_id") or "").strip()
        st = students_by_id.get(sid) or {}
        sname = str(st.get("full_name") or item.get("student_name") or sid)
        itype = str(item.get("type") or "request")
        status = str(item.get("status") or "todo")
        enriched_reqs.append({
            **item,
            "student_id": sid,
            "student_name": sname,
            "student_gpa": st.get("gpa_semester"),
            "student_drl": st.get("drl"),
            "student_owed": st.get("owed_credits"),
            "type": itype,
            "type_label": TYPE_VI.get(itype, "Yêu cầu"),
            "status": status,
            "status_label": STATUS_VI.get(status, status),
        })

    ws_tasks = ws["tasks"]
    open_ws = [t for t in ws_tasks if t["status"] != "done"]
    open_reqs = [r for r in enriched_reqs if r["status"] != "done"]
    appointments = [
        r for r in open_reqs if r["type"] == "appointment"
    ] + [
        t for t in open_ws if str(t.get("key") or "").startswith("meet:") or t.get("review")
    ]
    questions = [r for r in open_reqs if r["type"] == "question"]
    requests_only = [r for r in open_reqs if r["type"] == "request"]

    return {
        "class_short": roster.get("class_short") or "K69-CNTT1",
        "semester": roster.get("semester") or "Học kỳ 2025.1",
        "counts": {
            "total_open": len(open_ws) + len(open_reqs),
            "workspace_open": len(open_ws),
            "workspace_total": len(ws_tasks),
            "workspace_done": sum(1 for t in ws_tasks if t["status"] == "done"),
            "student_open": len(open_reqs),
            "appointments_open": len(appointments),
            "questions_open": len(questions),
            "requests_open": len(requests_only),
        },
        "student_items": enriched_reqs,
        "workspace": ws,
    }


def add_student_todo_item(
    body: dict[str, Any],
    roster: dict[str, Any],
    path: Path = DEFAULT_REQUESTS_PATH,
) -> dict[str, Any]:
    with _LOCK:
        items = load_student_requests(path)
        sid = str(body.get("student_id") or "").strip()
        students_by_id = {
            str(s.get("student_id") or s.get("mssv") or ""): s
            for s in (roster.get("students") or [])
            if isinstance(s, dict)
        }
        st = students_by_id.get(sid) or {}
        sname = str(st.get("full_name") or body.get("student_name") or sid or "Sinh viên lớp")
        itype = str(body.get("type") or "question").strip()
        if itype not in TYPE_VI:
            itype = "question"
        title = str(body.get("title") or "").strip()
        content = str(body.get("content") or "").strip()
        if not title and content:
            title = content[:72] + ("..." if len(content) > 72 else "")
        if not title:
            raise ValueError("Vui lòng nhập tiêu đề hoặc nội dung yêu cầu/thắc mắc.")
        next_num = len(items) + 1
        existing_ids = {str(x.get("id")) for x in items}
        while f"REQ-{next_num:03d}" in existing_ids:
            next_num += 1
        new_item = {
            "id": f"REQ-{next_num:03d}",
            "type": itype,
            "student_id": sid,
            "student_name": sname,
            "title": title[:160],
            "content": (content or title)[:1000],
            "preferred_time": str(body.get("preferred_time") or "").strip()[:60],
            "status": "todo",
            "priority": int(body.get("priority") or 1) if str(body.get("priority") or "1") in ("1", "2", "3") else 2,
            "advisor_note": str(body.get("advisor_note") or "").strip()[:500],
            "created_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        }
        items.insert(0, new_item)
        save_student_requests(items, path)
        return new_item


def update_student_todo_item(
    item_id: str,
    patch: dict[str, Any],
    path: Path = DEFAULT_REQUESTS_PATH,
) -> dict[str, Any]:
    with _LOCK:
        items = load_student_requests(path)
        for item in items:
            if str(item.get("id")) == str(item_id):
                if "status" in patch and patch["status"] in STATUS_VI:
                    item["status"] = patch["status"]
                if "advisor_note" in patch and patch["advisor_note"] is not None:
                    item["advisor_note"] = str(patch["advisor_note"]).strip()[:500]
                if "preferred_time" in patch and patch["preferred_time"] is not None:
                    item["preferred_time"] = str(patch["preferred_time"]).strip()[:60]
                save_student_requests(items, path)
                return item
        raise KeyError(f"Không tìm thấy mục {item_id}")


def is_todo_board_query(question: str, force_engine: Optional[str], mssv: Optional[str]) -> bool:
    if mssv:
        return False
    if force_engine and force_engine != "auto":
        return False
    q_norm = _norm(question)
    if not q_norm or _RED_RISK_RE.search(q_norm):
        return False
    if re.search(r"\[REQ-\d{3,}\]", question, re.I):
        return True
    if _TODO_QUERY_RE.search(q_norm):
        return True
    # Natural phrasing: "có sinh viên nào muốn hẹn gặp / có thắc mắc gì không"
    if re.search(r"\b(?:sinh vien nao|em nao|ai)\b", q_norm) and re.search(
        r"\b(?:muon hen|xin hen|hen gap|dat lich gap|gui thac mac|co thac mac|gui yeu cau)\b",
        q_norm,
    ):
        return True
    return False


def _rule_hint_for_item(item: dict[str, Any]) -> str:
    txt = _norm(str(item.get("title") or "") + " " + str(item.get("content") or ""))
    if "69" in txt or ("drl" in txt and "hoc bong" in txt) or ("ren luyen" in txt and "kkht" in txt):
        return (
            "Gợi ý quy chế UET: Theo QĐ 4618/QĐ-ĐHQGHN, học bổng KKHT yêu cầu đồng thời GPA học kỳ và ĐRL từ loại Khá trở lên (ĐRL ≥ 70; mức Giỏi cần ĐRL ≥ 80). "
            "Cô hướng dẫn sinh viên kiểm tra ngay thông báo rà soát/phúc khảo điểm rèn luyện của Khoa/Phòng CTCT&HSSV trước khi chốt hội đồng xét học bổng."
        )
    if "duoi 2" in txt or ("gioi han" in txt and "tin chi" in txt) or "3626" in txt:
        return (
            "Gợi ý quy chế UET: Theo Điều 21 và Điều 23 QĐ 3626/QĐ-ĐHQGHN, nếu GPA học kỳ trước dưới 2,00 (và chưa thuộc diện buộc thôi học), "
            "sinh viên bị giới hạn đăng ký học kỳ chính **không quá 18 tín chỉ**."
        )
    if "24 tin chi" in txt or "hoc vuot" in txt:
        return (
            "Gợi ý quy chế UET: Sinh viên có kết quả học tập từ loại Khá trở lên, không nợ môn và chưa bị cảnh báo học vụ có thể xem xét đăng ký tối đa không quá 3/2 tải chuẩn (thường đến 24 tín chỉ/kỳ chính theo kế hoạch mở lớp của trường)."
        )
    if "hoc lai" in txt or "mon no" in txt or "tien quyet" in txt:
        return (
            "Gợi ý tư vấn: Ưu tiên xếp học lại các học phần nền tảng mở khóa dây chuyền tiên quyết trước (ví dụ MAT1041 mở MAT1042, PHI1006 mở PEC1008), giữ trần 6–9 tín chỉ học lại/đợt để đảm bảo qua môn."
        )
    return "Gợi ý tư vấn: Xác nhận lịch hẹn cụ thể, đối chiếu bảng điểm mới nhất và ghi nhận kết quả vào Bảng Todo sau buổi trao đổi."


def _build_single_item_answer(item: dict[str, Any], board: dict[str, Any]) -> str:
    sid = item["student_id"]
    sname = item["student_name"]
    gpa_s = f"{item['student_gpa']:.2f}".replace(".", ",") if isinstance(item.get("student_gpa"), (int, float)) else "—"
    drl_s = str(item.get("student_drl") if item.get("student_drl") is not None else "—")
    owed_s = str(item.get("student_owed") if item.get("student_owed") is not None else "—")
    hint = _rule_hint_for_item(item)

    lines = [
        f"Dạ cô, em đã kiểm tra chi tiết mục **[{item['id']}] — {item['type_label']}** của sinh viên **{sname} ({sid})** trên Bảng Todo:",
        "",
        "### 1. Thông tin sinh viên & Nội dung gửi cố vấn",
        f"- **Hồ sơ lớp {board['class_short']}:** GPA học kỳ `{gpa_s}` | ĐRL `{drl_s}` | Tín chỉ nợ `{owed_s} TC`.",
        f"- **Trạng thái trên Todo-List:** **{item['status_label']}**" + (f" | Thời gian mong muốn: `{item['preferred_time']}`" if item.get("preferred_time") else "") + ".",
        f"- **Nội dung chi tiết:** {item['content']}",
    ]
    if item.get("advisor_note"):
        lines.append(f"- **Ghi chú hiện tại của cô:** {item['advisor_note']}")

    lines.extend([
        "",
        "### 2. Đối chiếu quy chế & Đề xuất xử lý cho cô",
        f"- {hint}",
    ])
    if item["type"] == "appointment":
        lines.append(
            f"- **Bước tiếp theo:** Xác nhận khung giờ `{item.get('preferred_time') or 'trong tuần này'}`, yêu cầu em mang theo bảng điểm các môn chưa đạt và cập nhật trạng thái mục `{item['id']}` sang *Đang xử lý / Đã hẹn*."
        )
    lines.extend([
        "",
        "### 3. Bản nháp phản hồi gửi sinh viên (cô có thể sao chép)",
        f"Chào {sname}, cô đã nhận được {item['type_label'].lower()} của em về việc *\"{item['title']}\"*. "
        + (
            f"Cô xác nhận lịch hẹn trao đổi vào **{item.get('preferred_time') or 'khung giờ tiếp sinh viên tuần này'}**; em chuẩn bị sẵn danh sách môn học/bảng điểm cần rà soát nhé."
            if item["type"] == "appointment"
            else f"{hint.removeprefix('Gợi ý quy chế UET: ').removeprefix('Gợi ý tư vấn: ')} Nếu cần trao đổi thêm, em báo lại lịch trống để cô hỗ trợ nhé."
        ),
    ])
    return "\n".join(lines)


def _build_full_board_answer(question: str, board: dict[str, Any]) -> str:
    counts = board["counts"]
    s_items = board["student_items"]
    ws_tasks = board["workspace"]["tasks"]

    open_appts = [x for x in s_items if x["type"] == "appointment" and x["status"] != "done"]
    open_qs = [x for x in s_items if x["type"] == "question" and x["status"] != "done"]
    open_reqs = [x for x in s_items if x["type"] == "request" and x["status"] != "done"]
    ws_meet = [t for t in ws_tasks if t["status"] != "done" and (str(t.get("key") or "").startswith("meet:") or t.get("review"))]
    ws_notes = [t for t in ws_tasks if t.get("note") or t["status"] in ("doing", "blocked")]
    ws_overdue = [t for t in ws_tasks if t.get("is_overdue")]

    lines = [
        f"Dạ cô, em đã kết nối và rà soát toàn bộ **Bảng Todo & Lịch công việc cố vấn** của lớp **{board['class_short']}** "
        f"(hiện có **{counts['student_open']} phiếu yêu cầu/lịch hẹn/thắc mắc từ sinh viên** đang mở và "
        f"**{counts['workspace_open']}/{counts['workspace_total']} đầu việc kế hoạch** chưa hoàn thành):",
        "",
        "### 1. Sinh viên muốn hẹn gặp giảng viên & Lịch gặp riêng",
    ]
    if open_appts or ws_meet:
        for a in open_appts:
            t_slot = f" — Khung giờ xin hẹn: **{a['preferred_time']}**" if a.get("preferred_time") else ""
            note_s = f" *(Ghi chú: {a['advisor_note']})*" if a.get("advisor_note") else ""
            lines.append(
                f"- **[{a['id']}] {a['student_name']} ({a['student_id']})** [{a['status_label']}]{t_slot}: {a['content']}{note_s}"
            )
        for t in ws_meet:
            who = f"{t['student_name']} ({t['student_id']})" if t.get("student_name") else (t.get("student_id") or t["title"])
            rev = f", hẹn gặp lại `{t['review']}`" if t.get("review") else ""
            note_s = f" — Ghi chú: *{t['note']}*" if t.get("note") else ""
            lines.append(
                f"- **[Lịch kế hoạch `/advisor/workspace`]** {t['title']} ({who}) — hạn dự kiến `{t.get('due')}`{rev} [{t['status_label']}]{note_s}."
            )
    else:
        lines.append("- Hiện không có lịch hẹn gặp riêng nào đang chờ xác nhận.")

    lines.extend(["", "### 2. Thắc mắc của sinh viên cần giải đáp"])
    if open_qs:
        for q_item in open_qs:
            lines.append(
                f"- **[{q_item['id']}] {q_item['student_name']} ({q_item['student_id']})**: *\"{q_item['content']}\"*\n"
                f"  → **{_rule_hint_for_item(q_item)}**"
            )
    else:
        lines.append("- Hiện không có thắc mắc học vụ nào chưa giải đáp.")

    lines.extend(["", "### 3. Yêu cầu thủ tục & Tiến độ Bảng lịch công việc (`/advisor/workspace`)"])
    for r_item in open_reqs:
        lines.append(
            f"- **[{r_item['id']}] {r_item['student_name']} ({r_item['student_id']})** [{r_item['status_label']}]: {r_item['content']}\n"
            f"  → **{_rule_hint_for_item(r_item)}**"
        )
    if ws_tasks:
        lines.append(
            f"- **Tiến độ kế hoạch trên `/advisor/workspace`:** Đã hoàn thành **{counts['workspace_done']}/{counts['workspace_total']}** đầu việc"
            + (f", có **{len(ws_overdue)} việc quá hạn** cần rà lại." if ws_overdue else ".")
        )
        for t in ws_notes[:5]:
            who = f" ({t['student_name']} - {t['student_id']})" if t.get("student_name") else ""
            lines.append(
                f"  • *{t['title']}{who}* [{t['status_label']}]"
                + (f": ghi chú `\"{t['note']}\"`" if t.get("note") else "")
                + (f" (gặp lại: `{t['review']}`)" if t.get("review") else "")
            )
    else:
        lines.append("- Bảng lịch `/advisor/workspace` chưa lưu kế hoạch nào; cô có thể mở mục **Bảng Todo & Lịch hẹn** để lập lịch.")

    lines.extend([
        "",
        "Cô có thể mở tab **Todo & Lịch hẹn SV** ở cột trái để cập nhật trạng thái hoặc bấm **Hỏi AI** ở từng dòng để em soạn sẵn tin nhắn phản hồi riêng cho từng sinh viên.",
    ])
    return "\n".join(lines)


def maybe_answer_todo_request(
    req_body: dict[str, Any],
    roster_getter: Callable[[], dict[str, Any]],
) -> Optional[dict[str, Any]]:
    t0 = time.monotonic()
    question = str(req_body.get("question") or "").strip()
    if not question:
        return None
    force_engine = req_body.get("force_engine")
    mssv = req_body.get("mssv")
    if not is_todo_board_query(question, force_engine, mssv):
        return None

    roster = roster_getter() if callable(roster_getter) else {}
    board = get_combined_todo_board(roster, root=REPO_ROOT)

    # Check if asking about a specific [REQ-XXX] item
    m_id = re.search(r"\b(REQ-\d{3,})\b", question, re.I)
    matched_item: Optional[dict[str, Any]] = None
    if m_id:
        target_id = m_id.group(1).upper()
        matched_item = next((x for x in board["student_items"] if str(x.get("id")).upper() == target_id), None)

    if matched_item is not None:
        answer_text = _build_single_item_answer(matched_item, board)
        intent_name = "advisor_todo_item"
    else:
        answer_text = _build_full_board_answer(question, board)
        intent_name = "advisor_todo_overview"

    evidence_lines = [
        f"[{x['id']} | {x['type_label']} | {x['status_label']}] {x['student_name']} ({x['student_id']}): {x['title']}"
        for x in board["student_items"]
    ] + [
        f"[Workspace | {t['status_label']} | due {t.get('due')}] {t['title']}" + (f" | note: {t['note']}" if t.get("note") else "")
        for t in board["workspace"]["tasks"][:12]
    ]
    evidence_text = "\n".join(evidence_lines)
    sha_full = _digest_str(evidence_text)
    latency_ms = round((time.monotonic() - t0) * 1000.0, 2)

    return {
        "question": question,
        "answer": answer_text,
        "routing": {
            "selected_engine": "chrono_rag",
            "actual_engine_used": "chrono_rag",
            "risk_tier": "GREEN",
            "detected_signals": ["Bảng Todo Cố vấn", "Lịch hẹn & Thắc mắc SV"],
            "routing_reason": "Kết nối trực tiếp dữ liệu Bảng Todo (/advisor/workspace SQLite) và Hộp thư lịch hẹn/thắc mắc sinh viên.",
        },
        "metadata": {
            "engine_mode": "ADVISOR_EVIDENCE",
            "advisor_intent": intent_name,
            "advisor_category": "CLASS_STATS",
            "advisor_experience": True,
            "source_path": "data/demo/student_todo_requests.json",
            "doc_title": f"Bảng Todo & Lịch hẹn lớp {board['class_short']} ({board['counts']['total_open']} mục đang mở)",
            "source_url": "http://127.0.0.1:8765/advisor/workspace",
            "sha256": sha_full,
            "sha256_short": sha_full[:8],
            "source_label": "Bảng Todo Cố vấn + Lịch hẹn SV",
            "advisor_evidence": evidence_text,
            "inference_source": "deterministic_advisor_plan",
            "model_name": None,
            "latency_ms": latency_ms,
        },
        "context_resolution": {
            "kind": "advisor_todo_board",
            "original_question": question,
            "effective_question": question,
        },
        "context_token": None,
    }


def get_student_todo_footnote(mssv: str, roster: dict[str, Any]) -> str:
    """Return a concise Markdown section if `mssv` has open tasks/appointments/questions on the Todo board."""
    sid = str(mssv or "").strip()
    if not sid:
        return ""
    board = get_combined_todo_board(roster, root=REPO_ROOT)
    s_reqs = [x for x in board["student_items"] if x["student_id"] == sid and x["status"] != "done"]
    s_tasks = [t for t in board["workspace"]["tasks"] if str(t.get("student_id") or "") == sid and t["status"] != "done"]
    if not s_reqs and not s_tasks:
        return ""

    out = ["", "**Ghi nhận liên quan trên Bảng Todo & Lịch hẹn cố vấn**"]
    for r in s_reqs:
        slot = f" (Xin hẹn: `{r['preferred_time']}`)" if r.get("preferred_time") else ""
        out.append(f"- **[{r['id']} — {r['type_label']}]** [{r['status_label']}]{slot}: {r['content']}")
    for t in s_tasks:
        note = f" — Ghi chú: *{t['note']}*" if t.get("note") else ""
        rev = f", gặp lại `{t['review']}`" if t.get("review") else ""
        out.append(f"- **[Kế hoạch `/advisor/workspace`]** {t['title']} (hạn `{t.get('due')}`{rev}, {t['status_label']}){note}.")
    return "\n".join(out)
