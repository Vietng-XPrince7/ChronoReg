"""Markdown serializer, round-trip parser, and JSONL exporter for generated QA sets (`src/rag/qa_markdown.py`)."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

_QA_BLOCK_RE = re.compile(
    r"<!--\s*qa:start\s+id=([A-Za-z0-9_]+)\s*-->\s*(.*?)\s*<!--\s*qa:end\s*-->",
    re.DOTALL,
)
_REJ_BLOCK_RE = re.compile(
    r"<!--\s*rejected:start\s+ref=([^\s>]+)\s*-->\s*```yaml\s*\n(.*?)\n```\s*<!--\s*rejected:end\s*-->",
    re.DOTALL,
)
_YAML_FENCE_RE = re.compile(r"```yaml\s*\n(.*?)\n```", re.DOTALL)


def _esc_cell(text: str, max_len: int = 120) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).replace("|", "\\|").strip()
    return (s[: max_len - 3] + "...") if len(s) > max_len else s


def render_questions_markdown(bundle: dict[str, Any]) -> str:
    """Render a generated QA `bundle` into a single deterministic, machine-parseable Markdown document."""
    meta = dict(bundle["metadata"])
    questions: list[dict[str, Any]] = list(bundle.get("questions") or [])
    rejected: list[dict[str, Any]] = list(bundle.get("rejected") or [])

    fm_yaml = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000).strip()
    lines: list[str] = [
        "---",
        fm_yaml,
        "---",
        "",
        "# Bộ câu hỏi RAG tự sinh (ứng viên, chưa duyệt)",
        "",
        "> Tài liệu này được sinh tự động từ các dòng dữ kiện có cấu trúc của ChronoReg RAG và đã qua 8 cổng kiểm định (G1–G8).",
        "> Trạng thái mặc định: `candidate` — tuyệt đối không nạp trực tiếp vào tập huấn luyện LoRA hoặc thay thế benchmark gốc khi chưa qua duyệt độc lập.",
        "",
        "## 1. Tóm tắt phân bổ",
        "",
        "### Theo nhóm câu hỏi (`category`)",
        "",
        "| Nhóm | Tổng số câu | `verified` | `rag_gap` |",
        "| --- | ---: | ---: | ---: |",
    ]

    cats_order = ["active_rule", "superseded_rule", "temporal_specific", "abstain"]
    for cat in cats_order:
        sub = [q for q in questions if q["category"] == cat]
        if not sub:
            continue
        v_cnt = sum(1 for q in sub if q.get("rag_check", {}).get("label") == "verified")
        g_cnt = sum(1 for q in sub if q.get("rag_check", {}).get("label") == "rag_gap")
        lines.append(f"| `{cat}` | {len(sub)} | {v_cnt} | {g_cnt} |")

    lines.extend([
        "",
        "### Theo chủ đề (`topic`) & Năm mục tiêu (`target_year`)",
        "",
        "| Chủ đề | Số câu | Năm áp dụng |",
        "| --- | ---: | --- |",
    ])
    by_top = Counter(q["topic"] for q in questions)
    for top, cnt in sorted(by_top.items()):
        yrs = sorted({q["target_year"] for q in questions if q["topic"] == top})
        yr_str = ", ".join(str(y) for y in yrs)
        lines.append(f"| `{top}` | {cnt} | {yr_str} |")

    year_counts = Counter(q["target_year"] for q in questions if q["category"] != "abstain")
    if year_counts:
        yr_summary = " · ".join(f"**{y}**: {year_counts[y]} câu" for y in sorted(year_counts))
        lines.extend(["", f"- **Phân bổ theo năm (không tính `abstain`)**: {yr_summary}"])

    # Section 2: RAG gaps table
    gaps = [q for q in questions if q.get("rag_check", {}).get("label") == "rag_gap"]
    lines.extend([
        "",
        f"## 2. Lỗi RAG phát hiện được (`rag_gap`: {len(gaps)} câu)",
        "",
    ])
    if not gaps:
        lines.append("Không phát hiện câu hỏi `rag_gap` nào — toàn bộ câu hỏi hợp lệ đều đạt `verified` (`key_fact_score = 1.0`, đúng nguồn và `OHR = 0.0`).")
    else:
        lines.extend([
            "| ID | Câu hỏi | RAG trả lời (`chrono_rag`) | Đáp án chuẩn | Văn bản nguồn |",
            "| --- | --- | --- | --- | --- |",
        ])
        for g in gaps:
            rag_ans = g.get("rag_check", {}).get("rag_answer", "")
            lines.append(
                f"| `{g['id']}` | {_esc_cell(g['question'], 95)} | {_esc_cell(rag_ans, 95)} "
                f"| {_esc_cell(g['ground_truth_answer'], 95)} | `{g.get('source_doc_id') or 'abstain'}` |"
            )

    # Section 3: Accepted questions with machine-readable YAML blocks
    lines.extend([
        "",
        f"## 3. Danh sách câu hỏi đạt chuẩn ({len(questions)} câu)",
        "",
    ])
    for q in questions:
        qid = q["id"]
        lines.extend([
            f"<!-- qa:start id={qid} -->",
            f"### {qid} · {q['category']} · {q['topic']} · {q['target_year']}",
            f"**Câu hỏi:** {q['question']}",
            "",
            f"**Đáp án chuẩn:** {q['ground_truth_answer']}",
            "",
            "```yaml",
            yaml.safe_dump(q, allow_unicode=True, sort_keys=False, width=1000).strip(),
            "```",
            "<!-- qa:end -->",
            "",
        ])

    # Section 4: Rejected candidates with explicit gate failure reasons
    lines.extend([
        f"## 4. Mục bị loại qua cổng kiểm định (`rejected`: {len(rejected)} mục)",
        "",
    ])
    if not rejected:
        lines.append("Không có ứng viên nào bị loại ở các cổng G1–G7.")
    else:
        for r in rejected:
            ref = re.sub(r"\s+", "_", str(r.get("candidate_ref", "cand")))
            lines.extend([
                f"<!-- rejected:start ref={ref} -->",
                "```yaml",
                yaml.safe_dump(r, allow_unicode=True, sort_keys=False, width=1000).strip(),
                "```",
                "<!-- rejected:end -->",
                "",
            ])

    return "\n".join(lines).rstrip() + "\n"


def write_questions_markdown(bundle: dict[str, Any], output_path: Path | str) -> Path:
    """Write rendered Markdown bundle to `output_path`, refusing unsafe corpus/benchmark paths."""
    out = Path(output_path)
    norm_parts = "/".join(out.as_posix().lower().split("/"))
    if "data/raw/uet/markdown" in norm_parts:
        raise ValueError("Refusing to write generated questions into data/raw/uet/markdown/ (corpus isolation rule).")
    if "data/qa_benchmark" in norm_parts or "data/benchmark" in norm_parts:
        raise ValueError("Refusing to overwrite frozen benchmark directory.")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_questions_markdown(bundle), encoding="utf-8", newline="\n")
    return out


def parse_questions_markdown(source: Path | str) -> dict[str, Any]:
    """Round-trip reader: parse a generated `.md` file (or raw string) back into `{metadata, questions, rejected}`."""
    if isinstance(source, Path):
        text = source.read_text(encoding="utf-8")
    elif "\n" not in source and len(source) < 260 and Path(source).is_file():
        text = Path(source).read_text(encoding="utf-8")
    else:
        text = str(source)

    metadata: dict[str, Any] = {}
    m_fm = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, flags=re.DOTALL)
    if m_fm:
        metadata = yaml.safe_load(m_fm.group(1)) or {}

    questions: list[dict[str, Any]] = []
    for m_q in _QA_BLOCK_RE.finditer(text):
        block_id, inner = m_q.group(1), m_q.group(2)
        m_y = _YAML_FENCE_RE.search(inner)
        if not m_y:
            raise ValueError(f"Missing YAML block inside qa:start id={block_id}")
        rec = yaml.safe_load(m_y.group(1))
        if not isinstance(rec, dict) or rec.get("id") != block_id:
            raise ValueError(f"ID mismatch in block {block_id}: {rec}")
        questions.append(rec)

    rejected: list[dict[str, Any]] = []
    for m_r in _REJ_BLOCK_RE.finditer(text):
        r_rec = yaml.safe_load(m_r.group(2))
        if isinstance(r_rec, dict):
            rejected.append(r_rec)

    return {
        "metadata": metadata,
        "questions": questions,
        "rejected": rejected,
    }


def export_questions_jsonl(
    bundle: dict[str, Any],
    output_path: Path | str,
    fmt: str = "benchmark",
    only_verified: bool = True,
) -> Path:
    """Export questions from a parsed `.md` bundle into evaluator (`benchmark`) or LoRA (`lora_candidate`) JSONL."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows_out: list[str] = []

    for q in bundle.get("questions") or []:
        if only_verified and q.get("rag_check", {}).get("label") != "verified":
            continue
        if fmt == "lora_candidate":
            if q["category"] == "abstain" or not (2022 <= int(q["target_year"]) <= 2026):
                continue
            rec = {
                "id": q["id"],
                "question": q["question"],
                "answer": q["ground_truth_answer"],
                "doc_id": q["source_doc_id"],
                "as_of_year": int(q["target_year"]),
                "academic_year": f"{int(q['target_year'])}-{int(q['target_year']) + 1}",
                "evidence_quote": q["evidence_quote"],
                "source_sha256": q["source_sha256"],
                "sha_tier": q.get("sha_tier", "unregistered"),
                "review_status": q.get("review_status", "candidate"),
            }
        elif fmt == "benchmark":
            if q["category"] == "abstain":
                continue
            rec = {
                "id": q["id"],
                "question": q["question"],
                "category": q["category"],
                "topic": q["topic"],
                "target_year": int(q["target_year"]),
                "as_of_year": int(q["target_year"]),
                "ground_truth_answer": q["ground_truth_answer"],
                "gold_answer": q["ground_truth_answer"],
                "key_facts": q["key_facts"],
                "outdated_trap_answer": q.get("outdated_trap_answer", ""),
                "outdated_answer": q.get("outdated_trap_answer", ""),
                "source_doc_id": q["source_doc_id"],
                "gold_doc_id": q["source_doc_id"],
                "source_clause": q["source_clause"],
                "source_sha256": q["source_sha256"],
                "type": q["category"],
            }
        else:
            raise ValueError(f"Unsupported export fmt={fmt!r} (expected 'benchmark' or 'lora_candidate')")
        rows_out.append(json.dumps(rec, ensure_ascii=False))

    out.write_text("\n".join(rows_out) + ("\n" if rows_out else ""), encoding="utf-8", newline="\n")
    return out
