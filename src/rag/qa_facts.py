"""Structured fact extraction from ChronoReg's parsed semantic lines (`src/rag/qa_facts.py`).

Design principle ("dữ kiện trước, câu hỏi sau"):
Every generated question originates from a deterministic `Fact` anchored to a real document
in `InMemoryRetriever`, with verbatim `values` (`key_facts`), provenance `source_sha256`,
and an `outdated_trap_answer` computed from actual adjacent/superseded document values.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .eval_adapter import InMemoryRetriever


@dataclass(frozen=True)
class Fact:
    fact_id: str
    fact_type: str
    topic: str
    category: str  # "active_rule" | "superseded_rule" | "temporal_specific" | "abstain"
    doc_id: str
    source_clause: str
    target_year: int
    entities: dict[str, str]
    values: list[str]
    evidence_quote: str
    source_sha256: str
    sha_tier: str  # "registered" | "unregistered" | "none"
    outdated_trap_answer: str = ""
    paired_newer_doc_id: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


# Curated out-of-domain / unsupported queries for the `abstain` category (Gate G8 expects RAG abstention).
ABSTAIN_PROBES: list[tuple[str, str, str]] = [
    ("ngoai_mien", "Ký túc xá Mỹ Đình của ĐHQGHN thu tiền thuê phòng bao nhiêu một tháng trong năm 2026?", "Lệ phí nội trú KTX thuộc Trung tâm Hỗ trợ Sinh viên ĐHQGHN, không nằm trong văn bản quy chế của UET."),
    ("ngoai_mien", "Ký túc xá Mễ Trì tính đơn giá tiền điện và nước sinh hoạt bao nhiêu một số?", "Đơn giá điện nước KTX Mễ Trì không nằm trong bộ văn bản quy chế UET."),
    ("ngoai_mien", "Phí gửi xe máy theo tháng tại hầm nhà E3 Trường Đại học Công nghệ là bao nhiêu?", "Phí trông giữ phương tiện tại nhà E3 không có trong kho văn bản quy chế học vụ."),
    ("ngoai_mien", "Điểm chuẩn ngành Y đa khoa của Trường Đại học Y Hà Nội năm 2025 là bao nhiêu?", "Dữ liệu dự án chỉ bao gồm văn bản của Trường Đại học Công nghệ - ĐHQGHN, không có Đại học Y Hà Nội."),
    ("ngoai_mien", "Học phí ngành Kế toán kiểm toán tại Đại học Kinh tế Quốc dân năm học 2025-2026 là bao nhiêu?", "Kho dữ liệu không chứa quy định học phí của Đại học Kinh tế Quốc dân."),
    ("ngoai_mien", "Ngành An toàn thông tin khóa QH-2025 tại UET yêu cầu tích lũy tổng cộng bao nhiêu tín chỉ?", "Kho văn bản CTĐT hiện có của UET không có ngành độc lập mang tên An toàn thông tin khóa QH-2025."),
    ("ngoai_mien", "Chương trình đào tạo ngành Kiến trúc nội thất tại UET gồm những môn học nào?", "Trường Đại học Công nghệ không đào tạo ngành Kiến trúc nội thất trong kho dữ liệu."),
    ("ngoai_mien", "Mức phạt nộp trễ sách quá hạn tại Trung tâm Thư viện ĐHQGHN là bao nhiêu tiền một ngày?", "Nội quy phạt quá hạn mượn sách thư viện không nằm trong kho văn bản quy chế đào tạo của UET."),
    ("ngoai_mien", "Thực đơn và giá suất ăn trưa tại căng tin nhà G2 Xuân Thủy là bao nhiêu?", "Thông tin dịch vụ ăn uống căng tin không thuộc phạm vi văn bản quy chế."),
    ("ngoai_mien", "Điểm chuẩn ngành Khoa học máy tính IT1 của Đại học Bách khoa Hà Nội năm 2026 là bao nhiêu?", "Kho dữ liệu không bao gồm thông báo điểm chuẩn của Đại học Bách khoa Hà Nội."),
    ("ngoai_mien", "Lệ phí cấp lại thẻ sinh viên bị mất tại Phòng Công tác sinh viên UET là bao nhiêu tiền?", "Kho văn bản hiện có không quy định con số lệ phí làm lại thẻ sinh viên."),
    ("ngoai_mien", "Thời tiết Hà Nội tuần khai giảng tháng 9 năm 2026 có mưa bão không?", "Thông tin dự báo thời tiết nằm ngoài hoàn toàn miền dữ liệu quy chế học vụ."),
    ("ngoai_mien", "Giá vàng SJC tại Hà Nội hôm nay là bao nhiêu một lượng?", "Thông tin thị trường tài chính nằm ngoài miền dữ liệu quy chế của trường."),
    ("ngoai_mien", "Học bổng toàn phần Chính phủ Nhật Bản MEXT năm 2026 trợ cấp bao nhiêu Yên mỗi tháng?", "Chi tiết mức sinh hoạt phí học bổng MEXT không nằm trong kho văn bản nội bộ UET."),
    ("ngoai_mien", "Ngành Luật thương mại quốc tế tại UET có điểm trúng tuyển năm 2024 là bao nhiêu?", "Trường Đại học Công nghệ không tuyển sinh ngành Luật thương mại quốc tế."),
    ("ngoai_mien", "Tiền đồng phục thể dục bắt buộc cho tân sinh viên UET năm 2025 là bao nhiêu đồng một bộ?", "Kho văn bản quy chế không có quy định thu tiền đồng phục thể dục."),
    ("ngoai_mien", "Mức đóng bảo hiểm y tế bắt buộc của sinh viên UET năm học 2025-2026 chính xác là bao nhiêu đồng?", "Mức thu BHYT theo lương cơ sở không nằm trong các văn bản học phí/quy chế đã nạp."),
    ("ngoai_mien", "Lịch chạy tàu điện tuyến Nhổn - Cầu Giấy qua cổng Xuân Thủy kết thúc lúc mấy giờ tối?", "Lịch vận hành giao thông công cộng không thuộc kho văn bản quy chế của UET."),
]


def load_sha_registry(repo_root: Path, retriever: InMemoryRetriever) -> tuple[dict[str, tuple[str, str]], str]:
    """Return ({doc_id: (sha256_hex, sha_tier)}, corpus_fingerprint).

    `sha_tier` is `"registered"` when present in `data/versioning/reviewed_documents.jsonl`,
    else `"unregistered"` computed directly from the underlying Markdown file bytes.
    """
    reg_map: dict[str, tuple[str, str]] = {}
    rev_path = repo_root / "data" / "versioning" / "reviewed_documents.jsonl"
    if rev_path.is_file():
        for line in rev_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                did = rec.get("doc_id", "")
                sha = rec.get("content_sha256", "")
                if did and sha:
                    reg_map[did] = (sha, "registered")

    for did, meta in sorted(retriever.doc_meta.items()):
        if did in reg_map:
            continue
        rel_src = meta.get("source_path", "")
        if rel_src:
            fpath = repo_root / rel_src
            if fpath.is_file():
                digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
                reg_map[did] = (digest, "unregistered")
                continue
        if did.endswith("-tkb"):
            tkb_file = repo_root / "data/raw/uet/markdown/Thoi_khoa_bieu_hoc_ki_I_2022_2023.md"
            if tkb_file.is_file():
                digest = hashlib.sha256(tkb_file.read_bytes()).hexdigest()
                reg_map[did] = (digest, "unregistered")

    fp_hasher = hashlib.sha256()
    for did in sorted(reg_map):
        fp_hasher.update(f"{did}:{reg_map[did][0]}\n".encode("utf-8"))
    return reg_map, fp_hasher.hexdigest()


class FactExtractor:
    """Extract clean, unambiguous, verbatim-grounded `Fact` objects across all RAG topics."""

    def __init__(self, retriever: InMemoryRetriever | None = None, repo_root: Path | None = None) -> None:
        self.repo_root = (repo_root or Path(__file__).resolve().parents[2]).resolve()
        self.retriever = retriever or InMemoryRetriever.from_corpus(self.repo_root)
        self.sha_map, self.corpus_fingerprint = load_sha_registry(self.repo_root, self.retriever)

    def _sha_info(self, doc_id: str) -> tuple[str, str]:
        return self.sha_map.get(doc_id, ("", "none"))

    def extract_all(self) -> list[Fact]:
        facts: list[Fact] = []
        facts.extend(self._extract_major_tuition_facts())
        facts.extend(self._extract_cohort_tuition_facts())
        facts.extend(self._extract_cutoff_facts())
        facts.extend(self._extract_curriculum_credit_facts())
        facts.extend(self._extract_curriculum_elective_facts())
        facts.extend(self._extract_curriculum_overview_facts())
        facts.extend(self._extract_course_credit_facts())
        facts.extend(self._extract_calendar_facts())
        facts.extend(self._extract_scholarship_facts())
        facts.extend(self._extract_issuance_and_research_facts())
        facts.extend(self._extract_abstain_facts())
        # Deterministic ordering
        facts.sort(key=lambda f: (f.fact_type, f.target_year, f.doc_id, f.fact_id))
        return facts

    # ------------------------------------------------------------------
    # 1. Per-major tuition (2024, 2025, 2026) + superseded pairs
    # ------------------------------------------------------------------
    def _extract_major_tuition_facts(self) -> list[Fact]:
        out: list[Fact] = []
        by_cn_year: dict[tuple[str, int], tuple[str, str, str, str, str, str]] = {}
        pat = re.compile(
            r"^\[Tổng hợp học phí ngành\s+(.+?)\s+\(mã\s+(CN\d{1,2})\)\s+năm học\s+(\d{4}-\d{4})\]\s+"
            r".*?nhóm\s+(CTĐT[^:]+):\s+mức học phí năm học\s+\d{4}-\d{4}\s+là\s+"
            r"(\d{2}\.\d{3}\.\d{3})\s+đồng/năm học(?:\s+\((\d\.\d{3}\.\d{3})\s+đồng/tháng;\s+(\d[\d.]*)\s+đồng/tín chỉ.*?\))?",
        )
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "tuition":
                continue
            yr = int(meta.get("start_year") or 0)
            for line in lines:
                m = pat.match(line)
                if not m:
                    continue
                maj_raw, cn_code, ay, group_lbl, yr_fee, mo_fee, tc_fee = (
                    m.group(1).strip(),
                    m.group(2).strip(),
                    m.group(3).strip(),
                    m.group(4).strip(),
                    m.group(5).strip(),
                    (m.group(6) or "").strip(),
                    (m.group(7) or "").strip(),
                )
                maj_clean = re.sub(r"\s*\([^)]*\)", "", maj_raw).strip()
                by_cn_year[(cn_code, yr)] = (did, maj_clean, ay, yr_fee, mo_fee, line)

        for (cn_code, yr), (did, maj_clean, ay, yr_fee, mo_fee, line) in sorted(by_cn_year.items()):
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            prev_info = by_cn_year.get((cn_code, yr - 1))
            next_info = by_cn_year.get((cn_code, yr + 1))

            trap = ""
            if prev_info and prev_info[3] != yr_fee:
                trap = f"Mức năm học {prev_info[2]} là {prev_info[3]} đồng/năm học (đã cũ, không phải mức năm {ay})."
            elif next_info and next_info[3] != yr_fee:
                trap = f"Nhầm với mức {next_info[3]} đồng/năm học của năm học {next_info[2]}."
            else:
                trap = f"Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho {maj_clean} ({cn_code})."

            vals = [maj_clean, cn_code, f"{yr_fee} đồng/năm học"]
            if mo_fee:
                vals.append(f"{mo_fee} đồng/tháng")

            cat = "active_rule" if yr == 2026 else "temporal_specific"
            out.append(Fact(
                fact_id=f"tuition_major:{cn_code}:{yr}",
                fact_type="tuition_major",
                topic="hoc_phi",
                category=cat,
                doc_id=did,
                source_clause=f"Tổng hợp học phí ngành {maj_clean} ({cn_code}) năm học {ay}",
                target_year=yr,
                entities={"major": maj_clean, "cn_code": cn_code, "academic_year": ay},
                values=vals,
                evidence_quote=line,
                source_sha256=sha,
                sha_tier=tier,
                outdated_trap_answer=trap,
            ))

            # Superseded pair when fee changed in yr + 1
            if next_info and next_info[3] != yr_fee:
                new_did, _, new_ay, new_yr_fee, _, new_line = next_info
                out.append(Fact(
                    fact_id=f"tuition_superseded:{cn_code}:{yr}_to_{yr+1}",
                    fact_type="tuition_superseded",
                    topic="hoc_phi",
                    category="superseded_rule",
                    doc_id=did,
                    source_clause=f"Đối chiếu học phí {maj_clean} ({cn_code}) {ay} -> {new_ay}",
                    target_year=yr,
                    entities={
                        "major": maj_clean,
                        "cn_code": cn_code,
                        "academic_year": ay,
                        "new_academic_year": new_ay,
                        "old_fee": f"{yr_fee} đồng/năm học",
                        "new_fee": f"{new_yr_fee} đồng/năm học",
                    },
                    values=[maj_clean, f"{yr_fee} đồng/năm học", f"{new_yr_fee} đồng/năm học"],
                    evidence_quote=f"{line} | {new_line}",
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer=f"Khẳng định mức cũ {yr_fee} đồng/năm học của năm {ay} vẫn giữ nguyên trong năm {new_ay}.",
                    paired_newer_doc_id=new_did,
                ))
        return out

    # ------------------------------------------------------------------
    # 2. Cohort / degree tuition table lines (2022-2026)
    # ------------------------------------------------------------------
    def _extract_cohort_tuition_facts(self) -> list[Fact]:
        out: list[Fact] = []
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "tuition" or meta.get("is_provisional"):
                continue
            yr = int(meta.get("start_year") or 0)
            if yr not in range(2022, 2027):
                continue
            ay = f"{yr}-{yr + 1}"
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            for idx, line in enumerate(lines):
                if not line.startswith("[ĐẠI HỌC"):
                    continue
                m_mo = re.search(r"Theo tháng:\s*(\d\.\d{3}\.\d{3})\s*đồng/tháng", line)
                m_tc = re.search(r"Theo tín chỉ:\s*(\d[\d.]*)\s*đồng/tín chỉ", line)
                if not (m_mo and m_tc):
                    continue
                mo_val, tc_val = m_mo.group(1), m_tc.group(1)
                scope_desc = ""
                if "QH-2021 trở về trước" in line and "CTĐT chuẩn" in line:
                    scope_desc = "CTĐT chuẩn khóa QH-2021 trở về trước"
                    anchor = "QH-2021"
                elif "QH-2022" in line and "Công nghệ Nông nghiệp" in line:
                    scope_desc = "CTĐT chuẩn khóa QH-2022 ngành Công nghệ Nông nghiệp"
                    anchor = "Công nghệ Nông nghiệp"
                elif "QH-2022" in line and "Hàng không vũ trụ" in line:
                    scope_desc = "CTĐT chuẩn khóa QH-2022 ngành Công nghệ Hàng không vũ trụ"
                    anchor = "Hàng không vũ trụ"
                elif "QH-2022" in line and "các ngành còn lại" in line.lower():
                    scope_desc = "CTĐT chuẩn khóa QH-2022 các ngành còn lại"
                    anchor = "QH-2022"
                elif "QH-2023 trở về sau" in line and "CTĐT chuẩn" in line:
                    scope_desc = "CTĐT chuẩn khóa QH-2023 trở về sau"
                    anchor = "QH-2023"
                elif "Thông tư 23" in line:
                    scope_desc = "CTĐT chất lượng cao theo Thông tư 23"
                    anchor = "Thông tư 23"
                elif "định mức kinh tế kỹ thuật" in line.lower():
                    scope_desc = "CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT)"
                    anchor = "định mức kinh tế kỹ thuật"
                if not scope_desc:
                    continue
                # Historical year rows become temporal_specific (distinct from BENCH_ACT_* active questions)
                if yr == 2026:
                    continue  # 2026 cohort rows are already covered by BENCH_ACT_001..007 -> avoid benchmark overlap!
                out.append(Fact(
                    fact_id=f"tuition_cohort:{did}:{idx}",
                    fact_type="tuition_cohort",
                    topic="hoc_phi",
                    category="temporal_specific",
                    doc_id=did,
                    source_clause=f"Bảng định mức học phí đại học ({scope_desc}) năm học {ay}",
                    target_year=yr,
                    entities={"scope_desc": scope_desc, "academic_year": ay},
                    values=[f"{mo_val} đồng/tháng", f"{tc_val} đồng/tín chỉ", anchor],
                    evidence_quote=line,
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer=f"Lấy nhầm định mức năm học 2026-2027 thay vì mức năm học {ay}.",
                ))
        return out

    # ------------------------------------------------------------------
    # 3. Admission cutoff scores across 2022-2026
    # ------------------------------------------------------------------
    def _extract_cutoff_facts(self) -> list[Fact]:
        out: list[Fact] = []
        parsed_rows: dict[tuple[str, int], tuple[str, str, str, str]] = {}
        pat_single = re.compile(
            r"^\[Điểm chuẩn / Điểm trúng tuyển năm (\d{4})\]\s+Ngành\s+(.+?)\s+\(mã xét tuyển\s+(CN\d{1,2})\):\s+"
            r"Điểm chuẩn / điểm trúng tuyển\s+(?:đại học chính quy|THPT)\s+năm\s+\d{4}\s+là\s+(\d{2}(?:[.,]\d{1,2})?)\s+điểm",
        )
        pat_multi = re.compile(
            r"^\[Điểm chuẩn / Điểm trúng tuyển năm (\d{4})\]\s+Ngành\s+(.+?)\s+\(mã xét tuyển\s+(CN\d{1,2})\):\s+"
            r"THPT\s+(\d{2}(?:[.,]\d{1,2})?)\s+điểm,\s+ĐGNL \(HSA\)\s+(\d{2}(?:[.,]\d{1,2})?)\s+điểm",
        )

        for did, lines in sorted(self.retriever.doc_lines.items()):
            if "phuong_thuc_khac" in did:
                continue
            for line in lines:
                m1 = pat_single.match(line)
                if m1:
                    yr = int(m1.group(1))
                    maj = re.sub(r"\s*\([^)]*\)", "", m1.group(2)).strip()
                    cn = m1.group(3).strip()
                    sc = m1.group(4).strip()
                    parsed_rows[(cn, yr)] = (did, maj, sc, line)
                    continue
                m2 = pat_multi.match(line)
                if m2:
                    yr = int(m2.group(1))
                    maj = re.sub(r"\s*\([^)]*\)", "", m2.group(2)).strip()
                    cn = m2.group(3).strip()
                    sc = m2.group(4).strip()
                    parsed_rows[(cn, yr)] = (did, maj, sc, line)

        for (cn, yr), (did, maj, sc, line) in sorted(parsed_rows.items()):
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            adj_trap = ""
            for adj_yr in (yr - 1, yr + 1):
                if (cn, adj_yr) in parsed_rows and parsed_rows[(cn, adj_yr)][2] != sc:
                    adj_sc = parsed_rows[(cn, adj_yr)][2]
                    adj_trap = f"Nhầm với điểm chuẩn năm {adj_yr} là {adj_sc} điểm."
                    break
            if not adj_trap:
                adj_trap = f"Nhầm điểm chuẩn của ngành khác trong kỳ tuyển sinh năm {yr}."

            out.append(Fact(
                fact_id=f"cutoff:{cn}:{yr}",
                fact_type="cutoff_score",
                topic="diem_chuan",
                category="temporal_specific",
                doc_id=did,
                source_clause=f"Bảng điểm trúng tuyển năm {yr}, mã {cn}",
                target_year=yr,
                entities={"major": maj, "cn_code": cn, "year": str(yr)},
                values=[maj, cn, sc],
                evidence_quote=line,
                source_sha256=sha,
                sha_tier=tier,
                outdated_trap_answer=adj_trap,
            ))
        return out

    # ------------------------------------------------------------------
    # 4. Curriculum total credits, electives, overview, and course catalog
    # ------------------------------------------------------------------
    def _extract_curriculum_credit_facts(self) -> list[Fact]:
        out: list[Fact] = []
        pat = re.compile(
            r"^\[Tổng hợp Chương trình đào tạo\]\s+Chương trình đào tạo ngành\s+(.+?)\s+\(([^)]+)\)\s+gồm tổng số\s+(1\d{2})\s+tín chỉ\."
        )
        seen_prog_cohort: set[tuple[str, str]] = set()
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "curriculum":
                continue
            doc_yr = int(meta.get("start_year") or 0)
            if doc_yr not in range(2022, 2027):
                continue
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            for line in lines:
                m = pat.match(line)
                if not m:
                    continue
                prog_raw, coh_lbl, tc_num = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
                # Ensure line's cohort matches this specific document's start_year (Gate G4)
                if str(doc_yr) not in coh_lbl:
                    continue
                prog_clean = re.sub(r"\s*\([^)]*\)", "", prog_raw).strip()
                q_cohort = f"QH-{doc_yr}"
                dedup_k = (prog_clean.lower(), q_cohort)
                if dedup_k in seen_prog_cohort:
                    continue
                seen_prog_cohort.add(dedup_k)
                out.append(Fact(
                    fact_id=f"cur_credits:{did}:{q_cohort}",
                    fact_type="curriculum_credits",
                    topic="ctdt",
                    category="temporal_specific",
                    doc_id=did,
                    source_clause=f"Tổng hợp Chương trình đào tạo ({coh_lbl})",
                    target_year=doc_yr,
                    entities={"major": prog_clean, "cohort": q_cohort, "cohort_full": coh_lbl},
                    values=[prog_clean, f"{tc_num} tín chỉ"],
                    evidence_quote=line,
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer=f"Nhầm số tín chỉ của khóa tuyển sinh khác không áp dụng cho {q_cohort}.",
                ))
        return out

    def _extract_curriculum_elective_facts(self) -> list[Fact]:
        out: list[Fact] = []
        pat = re.compile(
            r"^\[Tổng hợp các môn học tự chọn ngành\s+(.+?)\]\s+Danh sách đầy đủ\s+\((\d+)\s+học phần\)\s+"
            r"các môn học tự chọn và bổ trợ ngành\s+.+?\(([^)]+)\):\s+(.+)\.$"
        )
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "curriculum" or not meta.get("is_active", True):
                continue
            doc_yr = int(meta.get("start_year") or 0)
            if doc_yr not in range(2022, 2027):
                continue
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            for line in lines:
                m = pat.match(line)
                if not m:
                    continue
                prog_raw, n_cnt, coh_lbl, body_list = m.group(1).strip(), m.group(2).strip(), m.group(3).strip(), m.group(4)
                if int(n_cnt) < 4:
                    continue
                prog_clean = re.sub(r"\s*\([^)]*\)", "", prog_raw).strip()
                sample_codes = re.findall(r"\(([A-Z]{3}\d{4}[A-Z]?|UET\.[A-Z]{2,4}\d{4})", body_list)
                if len(sample_codes) < 2:
                    continue
                q_cohort = f"QH-{doc_yr}"
                vals = [prog_clean, f"{n_cnt} học phần", sample_codes[0], sample_codes[1]]
                out.append(Fact(
                    fact_id=f"cur_electives:{did}",
                    fact_type="curriculum_electives",
                    topic="ctdt",
                    category="temporal_specific",
                    doc_id=did,
                    source_clause=f"Khối học phần tự chọn & bổ trợ ({coh_lbl})",
                    target_year=doc_yr,
                    entities={"major": prog_clean, "cohort": q_cohort, "count": n_cnt},
                    values=vals,
                    evidence_quote=line,
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer="Chỉ liệt kê thiếu một vài môn từ thời khóa biểu 1 kỳ thay vì toàn bộ danh mục tự chọn.",
                ))
        return out

    def _extract_curriculum_overview_facts(self) -> list[Fact]:
        out: list[Fact] = []
        pat = re.compile(
            r"^\[Tổng quan Chương trình đào tạo\]\s+Chương trình đào tạo ngành\s+(.+?)\s+\(([^)]+)\)\s+"
            r"\(Mã ngành:\s*(\d{7})\s*\|\s*Danh hiệu:\s*([^|)]+)"
        )
        seen_maj: set[str] = set()
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "curriculum" or not meta.get("is_active", True):
                continue
            doc_yr = int(meta.get("start_year") or 0)
            if doc_yr not in range(2022, 2027):
                continue
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            for line in lines:
                m = pat.match(line)
                if not m:
                    continue
                prog_raw, coh_lbl, m_code, deg = m.group(1).strip(), m.group(2).strip(), m.group(3).strip(), m.group(4).strip()
                prog_clean = re.sub(r"\s*\([^)]*\)", "", prog_raw).strip()
                if prog_clean.lower() in seen_maj:
                    continue
                seen_maj.add(prog_clean.lower())
                out.append(Fact(
                    fact_id=f"cur_overview:{did}",
                    fact_type="curriculum_overview",
                    topic="ctdt",
                    category="active_rule",
                    doc_id=did,
                    source_clause=f"Giới thiệu chung CTĐT ngành {prog_clean} ({coh_lbl})",
                    target_year=doc_yr,
                    entities={"major": prog_clean, "major_code": m_code, "degree": deg},
                    values=[prog_clean, m_code],
                    evidence_quote=line,
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer="Nhầm mã ngành đào tạo 7 chữ số với ngành khác trong cùng khoa.",
                ))
        return out

    def _extract_course_credit_facts(self) -> list[Fact]:
        """Select courses whose code maps to a SINGLE unambiguous credit count across the entire catalog (Gate G7)."""
        out: list[Fact] = []
        by_code: dict[str, list[dict[str, Any]]] = {}
        for entry in getattr(self.retriever, "course_catalog", []):
            code = str(entry.get("code", "")).strip()
            cred = str(entry.get("credits", "")).strip()
            if not code or not cred.isdigit() or entry.get("is_proposal"):
                continue
            by_code.setdefault(code, []).append(entry)

        for code, entries in sorted(by_code.items()):
            distinct_creds = {str(e["credits"]) for e in entries}
            if len(distinct_creds) != 1:
                continue  # Ambiguous across cohorts/programs -> skip to satisfy Gate G7!
            non_tkb = [e for e in entries if not e.get("is_tkb")]
            if not non_tkb:
                continue
            chosen = non_tkb[0]
            did = str(chosen["doc_id"])
            yr = int(chosen.get("start_year") or 2022)
            if yr not in range(2022, 2027):
                continue
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            c_name = str(chosen["name"]).strip()
            c_cred = str(chosen["credits"]).strip()
            if len(c_name) < 4 or len(c_name) > 55 or "(" in c_name or ")" in c_name:
                continue
            # Find verbatim line in doc_lines where code is the actual course row (includes c_name & c_cred)
            ev_line = next(
                (
                    l for l in self.retriever.doc_lines.get(did, [])
                    if code in l and c_name.lower() in l.lower() and re.search(rf"\b{re.escape(c_cred)}\b", l)
                ),
                "",
            )
            if not ev_line:
                continue
            is_doc_active = bool(self.retriever.doc_meta.get(did, {}).get("is_active", True))
            c_cat = "active_rule" if is_doc_active else "temporal_specific"
            out.append(Fact(
                fact_id=f"course_cred:{code}",
                fact_type="course_credits",
                topic="ctdt",
                category=c_cat,
                doc_id=did,
                source_clause=f"Danh mục học phần ({code} - {c_name})",
                target_year=yr,
                entities={"course_code": code, "course_name": c_name, "credits": c_cred, "cohort": f"QH-{yr}"},
                values=[code, c_name, c_cred],
                evidence_quote=ev_line,
                source_sha256=sha,
                sha_tier=tier,
                outdated_trap_answer=f"Trả lời sai số tín chỉ của học phần {code} (không phải {c_cred} tín chỉ).",
            ))
        return out

    # ------------------------------------------------------------------
    # 5. Academic Calendar (HK I, HK II, HK phụ, Tết Nguyên đán)
    # ------------------------------------------------------------------
    def _extract_calendar_facts(self) -> list[Fact]:
        out: list[Fact] = []
        pat_hk = re.compile(
            r"^\[Tổng hợp (Học kỳ (?:I|II))\s+(\d{4}-\d{4})\]\s+Học kỳ (?:I|II)\s+\d{4}-\d{4}\s+chính thức bắt đầu từ ngày\s+"
            r"(\d{2}/\d{2}/\d{4})\s+và kết thúc vào ngày\s+(\d{2}/\d{2}/\d{4})"
        )
        pat_hkp = re.compile(
            r"^\[Tổng hợp Học kỳ phụ năm học\s+(\d{4}-\d{4})\]\s+Học kỳ phụ năm học\s+\d{4}-\d{4}\s+diễn ra từ ngày\s+"
            r"(\d{2}/\d{2}/\d{4})\s+đến ngày\s+(\d{2}/\d{2}/\d{4})"
        )
        pat_tet = re.compile(
            r"^\[Tổng hợp lịch nghỉ Tết Nguyên đán\]\s+Lịch nghỉ Tết Nguyên đán được bố trí trong\s+([^:]+):\s+(.+)\.$"
        )

        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "academic_calendar":
                continue
            yr = int(meta.get("start_year") or 0)
            if yr not in range(2022, 2027):
                continue
            ay = f"{yr}-{yr + 1}"
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            for line in lines:
                m_hk = pat_hk.match(line)
                if m_hk:
                    hk_name, ay_s, d_start, d_end = m_hk.group(1), m_hk.group(2), m_hk.group(3), m_hk.group(4)
                    out.append(Fact(
                        fact_id=f"cal:{hk_name}:{yr}",
                        fact_type="calendar_span",
                        topic="lich_hoc",
                        category="temporal_specific",
                        doc_id=did,
                        source_clause=f"Kế hoạch thời gian {hk_name} năm học {ay_s}",
                        target_year=yr,
                        entities={"event_name": hk_name, "academic_year": ay_s},
                        values=[d_start, d_end],
                        evidence_quote=line,
                        source_sha256=sha,
                        sha_tier=tier,
                        outdated_trap_answer=f"Nhầm mốc ngày bắt đầu/kết thúc {hk_name} của năm học khác không phải {ay_s}.",
                    ))
                    continue
                m_hkp = pat_hkp.match(line)
                if m_hkp:
                    ay_s, d_start, d_end = m_hkp.group(1), m_hkp.group(2), m_hkp.group(3)
                    out.append(Fact(
                        fact_id=f"cal:hkp:{yr}",
                        fact_type="calendar_span",
                        topic="lich_hoc",
                        category="temporal_specific",
                        doc_id=did,
                        source_clause=f"Kế hoạch Học kỳ phụ năm học {ay_s}",
                        target_year=yr,
                        entities={"event_name": "Học kỳ phụ", "academic_year": ay_s},
                        values=[d_start, d_end],
                        evidence_quote=line,
                        source_sha256=sha,
                        sha_tier=tier,
                        outdated_trap_answer=f"Trả lời nhầm tuần thi cuối hoặc mốc ngày Học kỳ phụ của năm học khác thay vì {d_start} - {d_end}.",
                    ))
                    continue
                m_tet = pat_tet.match(line)
                if m_tet:
                    dur_lbl, ranges_str = m_tet.group(1).strip(), m_tet.group(2).strip()
                    first_rng = ranges_str.split(",")[0].strip()
                    out.append(Fact(
                        fact_id=f"cal:tet:{yr}",
                        fact_type="calendar_span",
                        topic="lich_hoc",
                        category="temporal_specific",
                        doc_id=did,
                        source_clause=f"Lịch nghỉ Tết Nguyên đán năm học {ay}",
                        target_year=yr,
                        entities={"event_name": "Lịch nghỉ Tết Nguyên đán", "academic_year": ay},
                        values=[first_rng],
                        evidence_quote=line,
                        source_sha256=sha,
                        sha_tier=tier,
                        outdated_trap_answer=f"Nhầm lịch nghỉ Tết Âm lịch của năm học khác không phải năm học {ay}.",
                    ))
        return out

    # ------------------------------------------------------------------
    # 6. Scholarship KKHT monetary tiers & rules (2023-2026)
    # ------------------------------------------------------------------
    def _extract_scholarship_facts(self) -> list[Fact]:
        out: list[Fact] = []
        pat_tier = re.compile(
            r"\]\s*([^|\]]+?)\s*\|\s*Loại Xuất sắc:\s*(\d[\d.]*)\s*đồng/tháng\s*\|\s*Loại Giỏi:\s*(\d[\d.]*)\s*đồng/tháng(?:\s*\|\s*Loại Khá:\s*(\d[\d.]*)\s*đồng/tháng)?",
            re.IGNORECASE,
        )
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            if meta.get("topic") != "scholarship":
                continue
            yr = int(meta.get("start_year") or 0)
            if yr not in range(2022, 2027):
                continue
            ay = f"{yr}-{yr + 1}"
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            for idx, line in enumerate(lines):
                m = pat_tier.search(line)
                if not m:
                    continue
                cohort_grp, xs_val, gioi_val = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
                cohort_clean = re.sub(r"\s*\(khóa QH-\d{4}\)", "", cohort_grp).strip()
                if len(cohort_clean) < 4 or len(cohort_clean) > 70:
                    continue
                out.append(Fact(
                    fact_id=f"schol_tier:{did}:{idx}",
                    fact_type="scholarship_tier",
                    topic="hoc_bong",
                    category="temporal_specific",
                    doc_id=did,
                    source_clause=f"Bảng mức học bổng KKHT ({cohort_clean}) năm học {ay}",
                    target_year=yr,
                    entities={"cohort_group": cohort_clean, "academic_year": ay},
                    values=[f"{xs_val} đồng/tháng", f"{gioi_val} đồng/tháng"],
                    evidence_quote=line,
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer=f"Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải {ay}.",
                ))
        return out

    # ------------------------------------------------------------------
    # 7. Decision issuance & SVNCKH research schedules
    # ------------------------------------------------------------------
    def _extract_issuance_and_research_facts(self) -> list[Fact]:
        out: list[Fact] = []
        pat_dec = re.compile(
            r"^\[Thông tin ban hành & hiệu lực\]\s+Văn bản kèm theo Quyết định/Kế hoạch số\s+([0-9]{2,5}/(?:QĐ|KH|TB)-[A-ZĐ0-9]+)"
            r"(?:\s+ban hành ngày\s+(\d{2}/\d{2}/20\d{2}))?"
        )
        for did, lines in sorted(self.retriever.doc_lines.items()):
            meta = self.retriever.doc_meta.get(did, {})
            topic = meta.get("topic", "")
            yr = int(meta.get("start_year") or 0)
            if yr not in range(2022, 2027) or topic not in ("tuition", "scholarship", "research", "training_rules"):
                continue
            if meta.get("is_provisional") or meta.get("is_extended"):
                continue
            sha, tier = self._sha_info(did)
            if not sha:
                continue
            ay = f"{yr}-{yr + 1}"
            title = str(meta.get("title", "")).strip()
            for line in lines[:4]:
                m = pat_dec.match(line)
                if not m:
                    continue
                dec_code = m.group(1).strip()
                issued_dt = (m.group(2) or "").strip()
                vals = [dec_code]
                if issued_dt:
                    vals.append(issued_dt)
                out.append(Fact(
                    fact_id=f"issuance:{did}",
                    fact_type="decision_issuance",
                    topic="quy_che_nckh",
                    category="temporal_specific",
                    doc_id=did,
                    source_clause="Thông tin ban hành & hiệu lực văn bản",
                    target_year=yr,
                    entities={"doc_title": title, "academic_year": ay, "decision_code": dec_code},
                    values=vals,
                    evidence_quote=line,
                    source_sha256=sha,
                    sha_tier=tier,
                    outdated_trap_answer=f"Trích nhầm số hiệu Quyết định của năm học khác thay vì {dec_code}.",
                ))
                break
        return out

    # ------------------------------------------------------------------
    # 8. Negative / Out-of-domain (`abstain`) probes
    # ------------------------------------------------------------------
    def _extract_abstain_facts(self) -> list[Fact]:
        out: list[Fact] = []
        for idx, (top, q_text, rationale) in enumerate(ABSTAIN_PROBES, start=1):
            out.append(Fact(
                fact_id=f"abstain:{idx:03d}",
                fact_type="abstain_ood",
                topic=top,
                category="abstain",
                doc_id="",
                source_clause="Ngoài phạm vi văn bản quy chế trong kho dữ liệu",
                target_year=2026,
                entities={"raw_question": q_text, "rationale": rationale},
                values=["Không tìm thấy thông tin phù hợp"],
                evidence_quote="",
                source_sha256="",
                sha_tier="none",
                outdated_trap_answer="",
            ))
        return out
