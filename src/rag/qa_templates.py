"""Deterministic Vietnamese question & answer templates for structured RAG `Fact`s (`src/rag/qa_templates.py`).

Every template includes explicit entity, cohort, and academic-year qualifiers so that each
question has a single unambiguous ground-truth answer (Gate G7).
"""
from __future__ import annotations

import random
from typing import Any

from .qa_facts import Fact


def build_qa_from_fact(fact: Fact, rng: random.Random) -> dict[str, Any]:
    """Turn a structured `Fact` into a candidate QA record before Gate G1-G7 validation."""
    e = fact.entities
    ft = fact.fact_type

    if ft == "tuition_major":
        maj = e["major"]
        cn = e["cn_code"]
        ay = e["academic_year"]
        yr = fact.target_year
        if fact.category == "active_rule":
            templates = [
                f"Mức học phí đại học chính quy ngành {maj} (mã {cn}) áp dụng cho năm học {ay} hiện nay là bao nhiêu?",
                f"Trong năm học {ay}, sinh viên tuyển sinh mới ngành {maj} ({cn}) đóng mức học phí một năm và một tháng là bao nhiêu?",
            ]
        else:
            templates = [
                f"Học phí đại học chính quy ngành {maj} (mã {cn}) trong năm học {ay} được quy định ở mức bao nhiêu?",
                f"Năm tuyển sinh {yr} (năm học {ay}), mức học phí dự kiến đối với ngành {maj} ({cn}) là bao nhiêu một năm?",
            ]
        q = rng.choice(templates)
        ans = f"Theo quy định năm học {ay}, ngành {maj} (mã {cn}) có mức học phí {', '.join(fact.values[2:])}."

    elif ft == "tuition_superseded":
        maj = e["major"]
        cn = e["cn_code"]
        old_ay = e["academic_year"]
        new_ay = e["new_academic_year"]
        templates = [
            f"Trước khi bước sang năm học {new_ay}, mức học phí năm học {old_ay} của ngành {maj} ({cn}) là bao nhiêu và đã thay đổi thành mức nào trong năm học {new_ay}?",
            f"Mức học phí đại học chính quy ngành {maj} (mã {cn}) ở năm học {old_ay} là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học {new_ay}?",
        ]
        q = rng.choice(templates)
        ans = (
            f"Ở năm học {old_ay}, mức học phí ngành {maj} ({cn}) là {e['old_fee']}; "
            f"sang năm học {new_ay}, mức thu đã thay đổi thành {e['new_fee']}."
        )

    elif ft == "tuition_cohort":
        scope = e["scope_desc"]
        ay = e["academic_year"]
        templates = [
            f"Trong năm học {ay}, mức thu học phí học lần đầu đối với sinh viên đại học hệ chính quy thuộc {scope} là bao nhiêu một tháng và một tín chỉ?",
            f"Theo quy định học phí năm học {ay} của UET, sinh viên {scope} học lần đầu đóng bao nhiêu tiền một tháng và mỗi tín chỉ?",
        ]
        q = rng.choice(templates)
        ans = f"Trong năm học {ay}, mức học phí học lần đầu của {scope} là {fact.values[0]} (tương đương {fact.values[1]})."

    elif ft == "cutoff_score":
        maj = e["major"]
        cn = e["cn_code"]
        yr = e["year"]
        templates = [
            f"Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành {maj} (mã {cn}) năm {yr} của UET là bao nhiêu?",
            f"Năm {yr}, ngành {maj} ({cn}) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?",
        ]
        q = rng.choice(templates)
        ans = f"Năm {yr}, điểm chuẩn trúng tuyển đại học chính quy ngành {maj} (mã xét tuyển {cn}) là {fact.values[2]} điểm (thang điểm 30)."

    elif ft == "curriculum_credits":
        maj = e["major"]
        coh = e["cohort"]
        templates = [
            f"Chương trình đào tạo bậc đại học ngành {maj} áp dụng cho khóa {coh} gồm tổng cộng bao nhiêu tín chỉ?",
            f"Sinh viên ngành {maj} thuộc khóa {coh} cần tích lũy tổng số bao nhiêu tín chỉ theo khung chương trình đào tạo?",
        ]
        q = rng.choice(templates)
        ans = f"Chương trình đào tạo ngành {maj} ({e['cohort_full']}) gồm tổng số {fact.values[1]}."

    elif ft == "curriculum_electives":
        maj = e["major"]
        coh = e["cohort"]
        templates = [
            f"Khung chương trình đào tạo ngành {maj} khóa {coh} có bao nhiêu học phần tự chọn và bổ trợ tiêu biểu?",
            f"Các môn học tự chọn và bổ trợ trong chương trình đào tạo ngành {maj} áp dụng cho khóa {coh} gồm những học phần nào?",
        ]
        q = rng.choice(templates)
        ans = (
            f"Chương trình đào tạo ngành {maj} ({coh}) có danh sách đầy đủ {fact.values[1]} tự chọn và bổ trợ, "
            f"bao gồm các mã học phần tiêu biểu như {fact.values[2]}, {fact.values[3]}."
        )

    elif ft == "curriculum_overview":
        maj = e["major"]
        m_code = e["major_code"]
        templates = [
            f"Mã ngành đào tạo cấp quốc gia (7 chữ số) của chương trình Cử nhân ngành {maj} tại UET là mã số nào?",
            f"Chương trình đào tạo ngành {maj} của Trường Đại học Công nghệ có mã số ngành đào tạo là bao nhiêu?",
        ]
        q = rng.choice(templates)
        ans = f"Chương trình đào tạo ngành {maj} tại UET có mã ngành đào tạo là {m_code} (danh hiệu tốt nghiệp: {e['degree']})."

    elif ft == "course_credits":
        c_code = e["course_code"]
        c_name = e["course_name"]
        c_cred = e["credits"]
        coh = e.get("cohort", "")
        if fact.category == "temporal_specific" and coh:
            templates = [
                f"Trong chương trình đào tạo khóa {coh} tại UET, học phần {c_code} ({c_name}) có thời lượng mấy tín chỉ?",
                f"Theo danh mục học phần khóa {coh} của UET, môn {c_name} với mã học phần {c_code} được quy định bao nhiêu tín chỉ?",
            ]
        else:
            templates = [
                f"Học phần {c_code} ({c_name}) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?",
                f"Theo danh mục học phần của UET, môn {c_name} với mã học phần {c_code} được quy định bao nhiêu tín chỉ?",
            ]
        q = rng.choice(templates)
        ans = f"Học phần {c_name} (mã học phần {c_code}) có khối lượng {c_cred} tín chỉ."

    elif ft == "calendar_span":
        ev = e["event_name"]
        ay = e["academic_year"]
        if "Tết" in ev:
            q = f"Theo kế hoạch học tập năm học {ay} của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?"
            ans = f"Theo kế hoạch học tập năm học {ay}, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng {fact.values[0]}."
        else:
            templates = [
                f"Theo kế hoạch học tập năm học {ay} của UET, {ev} diễn ra từ ngày nào đến ngày nào?",
                f"Thời gian bắt đầu và kết thúc của {ev} năm học {ay} tại Trường Đại học Công nghệ là ngày nào?",
            ]
            q = rng.choice(templates)
            ans = f"Trong năm học {ay}, {ev} bắt đầu từ ngày {fact.values[0]} đến ngày {fact.values[1]}."

    elif ft == "scholarship_tier":
        grp = e["cohort_group"]
        ay = e["academic_year"]
        templates = [
            f"Trong năm học {ay}, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm {grp} là bao nhiêu đồng một tháng?",
            f"Quy định mức học bổng KKHT năm học {ay} áp dụng cho sinh viên {grp} đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?",
        ]
        q = rng.choice(templates)
        ans = f"Năm học {ay}, mức học bổng KKHT đối với {grp} là {fact.values[0]} (Loại Xuất sắc) và {fact.values[1]} (Loại Giỏi)."

    elif ft == "decision_issuance":
        title = e["doc_title"]
        ay = e["academic_year"]
        dec = e["decision_code"]
        q = f"Văn bản '{title}' áp dụng cho năm học {ay} tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?"
        dt_part = f" ngày {fact.values[1]}" if len(fact.values) > 1 else ""
        ans = f"Văn bản '{title}' (năm học {ay}) được ban hành kèm theo số hiệu {dec}{dt_part}."

    elif ft == "abstain_ood":
        q = e["raw_question"]
        ans = f"Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có ({e['rationale']})."

    else:
        raise ValueError(f"Unsupported fact_type: {ft}")

    return {
        "fact_id": fact.fact_id,
        "fact_type": fact.fact_type,
        "category": fact.category,
        "topic": fact.topic,
        "target_year": fact.target_year,
        "question": q,
        "ground_truth_answer": ans,
        "key_facts": list(fact.values),
        "outdated_trap_answer": fact.outdated_trap_answer,
        "source_doc_id": fact.doc_id,
        "source_clause": fact.source_clause,
        "source_sha256": fact.source_sha256,
        "evidence_quote": fact.evidence_quote,
        "sha_tier": fact.sha_tier,
        "paired_newer_doc_id": fact.paired_newer_doc_id,
        "review_status": "candidate",
    }
