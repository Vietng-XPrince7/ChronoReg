"""Tests for ChronoReg Auto Question Generator, Gates G1-G8, byte determinism, and Markdown round-trip."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from src.eval.metrics import key_fact_score
from src.rag.eval_adapter import InMemoryRetriever, RAGEvalAdapter
from src.rag.qa_facts import FactExtractor
from src.rag.qa_generator import (
    RAGQuestionGenerator,
    _jaccard,
    _word_set,
    load_frozen_benchmark_questions,
    verify_paraphrase_safety,
)
from src.rag.qa_markdown import (
    export_questions_jsonl,
    parse_questions_markdown,
    render_questions_markdown,
    write_questions_markdown,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def shared_generator() -> RAGQuestionGenerator:
    ret = InMemoryRetriever.from_corpus(REPO_ROOT)
    adp = RAGEvalAdapter(ret)
    return RAGQuestionGenerator(repo_root=REPO_ROOT, retriever=ret, adapter=adp)


def test_fact_extractor_yields_rich_grounded_facts_across_topics(shared_generator: RAGQuestionGenerator) -> None:
    facts = shared_generator.extractor.extract_all()
    assert len(facts) >= 180

    by_type: dict[str, int] = {}
    for f in facts:
        by_type[f.fact_type] = by_type.get(f.fact_type, 0) + 1
        if f.category != "abstain":
            assert len(f.source_sha256) == 64
            assert key_fact_score(f.evidence_quote, f.values) == 1.0

    for core_ft in ("tuition_major", "cutoff_score", "curriculum_credits", "curriculum_electives", "calendar_span", "abstain_ood"):
        assert by_type.get(core_ft, 0) >= 8, f"Expected >= 8 facts for {core_ft}, got {by_type.get(core_ft, 0)}"


def test_gates_g1_to_g7_reject_invalid_and_record_explicit_reasons(shared_generator: RAGQuestionGenerator) -> None:
    valid_doc = "uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3"
    valid_sha, _ = shared_generator.extractor.sha_map[valid_doc]
    bench_q = shared_generator.benchmark_refs[0][1]

    bad_candidates = [
        # G1: bad category
        {"fact_id": "bad_g1", "category": "unknown_cat", "topic": "hoc_phi", "target_year": 2026, "question": "Q?", "ground_truth_answer": "A", "key_facts": ["1"]},
        # G2: mismatched SHA-256
        {"fact_id": "bad_g2", "category": "active_rule", "topic": "hoc_phi", "target_year": 2026, "question": "Học phí 2026?", "ground_truth_answer": "570.000", "key_facts": ["570.000"], "source_doc_id": valid_doc, "source_clause": "Mục A", "source_sha256": "0" * 64, "evidence_quote": "570.000"},
        # G3: hallucinated key_fact not in evidence_quote
        {"fact_id": "bad_g3", "category": "active_rule", "topic": "hoc_phi", "target_year": 2026, "question": "Học phí mới?", "ground_truth_answer": "99.999.000 đồng", "key_facts": ["99.999.000"], "source_doc_id": valid_doc, "source_clause": "Mục A", "source_sha256": valid_sha, "evidence_quote": "Mức thu là 3.600.000 đồng/tháng", "outdated_trap_answer": "cũ"},
        # G4: wrong target_year vs doc start_year
        {"fact_id": "bad_g4", "category": "temporal_specific", "topic": "hoc_phi", "target_year": 2023, "question": "Năm 2023 đóng bao nhiêu?", "ground_truth_answer": "3.600.000", "key_facts": ["3.600.000"], "source_doc_id": valid_doc, "source_clause": "Mục A", "source_sha256": valid_sha, "evidence_quote": "3.600.000"},
        # G5: superseded_rule missing outdated_trap_answer
        {"fact_id": "bad_g5", "category": "superseded_rule", "topic": "hoc_phi", "target_year": 2025, "question": "Năm 2025 học phí bao nhiêu?", "ground_truth_answer": "3.400.000", "key_facts": ["3.400.000"], "source_doc_id": "uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2", "source_clause": "Mục A", "source_sha256": shared_generator.extractor.sha_map["uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2"][0], "evidence_quote": "3.400.000", "outdated_trap_answer": ""},
        # G6: benchmark leakage (exact match with frozen BENCH_ACT_001)
        {"fact_id": "bad_g6", "category": "active_rule", "topic": "hoc_phi", "target_year": 2026, "question": bench_q, "ground_truth_answer": "2.090.000", "key_facts": ["2.090.000"], "source_doc_id": valid_doc, "source_clause": "Mục A", "source_sha256": valid_sha, "evidence_quote": "2.090.000", "outdated_trap_answer": "1.850.000"},
        # G7: ambiguous course query without course code
        {"fact_id": "bad_g7", "fact_type": "course_credits", "category": "active_rule", "topic": "ctdt", "target_year": 2025, "question": "Môn Trí tuệ nhân tạo có mấy tín chỉ?", "ground_truth_answer": "3 tín chỉ", "key_facts": ["3"], "source_doc_id": "uet-curriculum-artificial-intelligence-QH-2025-plus", "source_clause": "Bảng môn học", "source_sha256": shared_generator.extractor.sha_map["uet-curriculum-artificial-intelligence-QH-2025-plus"][0], "evidence_quote": "3 tín chỉ", "outdated_trap_answer": "4 TC"},
    ]

    bundle = shared_generator.generate_dataset(count=15, seed=42, self_check=False, extra_candidates=bad_candidates)
    rej_reasons = {r["candidate_ref"]: r["reason"] for r in bundle["rejected"]}
    assert rej_reasons["bad_g1"].startswith("G1_SCHEMA")
    assert rej_reasons["bad_g2"].startswith("G2_PROVENANCE")
    assert rej_reasons["bad_g3"].startswith("G3_GROUNDING")
    assert rej_reasons["bad_g4"].startswith("G4_TEMPORAL")
    assert rej_reasons["bad_g5"].startswith("G5_TRAP")
    assert rej_reasons["bad_g6"].startswith("G6_LEAKAGE")
    assert rej_reasons["bad_g7"].startswith("G7_AMBIGUOUS")


def test_paraphrase_safety_guardrail(shared_generator: RAGQuestionGenerator) -> None:
    bench_words = [(bid, bw) for bid, _, bw in shared_generator.benchmark_refs]
    orig = "Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Hệ thống thông tin (mã CN14) năm 2025 của UET là bao nhiêu?"

    # Valid paraphrase preserving CN14 and 2025
    ok1, _ = verify_paraphrase_safety(
        orig,
        "Cho mình hỏi năm 2025 ngành Hệ thống thông tin (CN14) của UET lấy điểm chuẩn THPT là bao nhiêu?",
        bench_words,
    )
    assert ok1 is True

    # Rejects altered year (2025 -> 2026)
    ok2, r2 = verify_paraphrase_safety(
        orig,
        "Cho mình hỏi năm 2026 ngành Hệ thống thông tin (CN14) của UET lấy điểm chuẩn THPT là bao nhiêu?",
        bench_words,
    )
    assert ok2 is False and "numbers" in r2

    # Rejects dropped CN code
    ok3, r3 = verify_paraphrase_safety(
        orig,
        "Cho mình hỏi năm 2025 ngành Hệ thống thông tin của UET lấy điểm chuẩn THPT là bao nhiêu?",
        bench_words,
    )
    assert ok3 is False and "cn_codes" in r3

    # Offline resilience: exception in paraphrase_fn keeps original question intact
    def _failing_llm(_q: str) -> str:
        raise RuntimeError("network offline")

    b_fail = shared_generator.generate_dataset(count=6, seed=99, paraphrase=True, paraphrase_fn=_failing_llm, self_check=False)
    assert len(b_fail["questions"]) == 6
    assert all(q["paraphrased"] is False for q in b_fail["questions"])


def test_byte_for_byte_determinism_markdown_roundtrip_and_isolation(
    shared_generator: RAGQuestionGenerator,
    tmp_path: Path,
) -> None:
    b1 = shared_generator.generate_dataset(count=150, seed=20261127, self_check=True)
    b2 = shared_generator.generate_dataset(count=150, seed=20261127, self_check=True)

    md1 = render_questions_markdown(b1)
    md2 = render_questions_markdown(b2)
    # Byte-for-byte reproducibility requirement
    assert hashlib.sha256(md1.encode("utf-8")).hexdigest() == hashlib.sha256(md2.encode("utf-8")).hexdigest()

    # Check 150 scale, >= 10 per year (2022..2026), 0 ungrounded key_facts, 0 benchmark leakage (Jaccard < 0.75)
    qs = b1["questions"]
    assert len(qs) == 150
    for yr in (2022, 2023, 2024, 2025, 2026):
        yr_cnt = sum(1 for q in qs if q["category"] != "abstain" and q["target_year"] == yr)
        assert yr_cnt >= 10, f"Year {yr} has only {yr_cnt} questions (< 10)"

    bench_refs = load_frozen_benchmark_questions(REPO_ROOT)
    for q in qs:
        qw = _word_set(q["question"])
        for bid, _, bw in bench_refs:
            assert _jaccard(qw, bw) < 0.75, f"Leakage with {bid}"
        if q["category"] != "abstain":
            assert key_fact_score(q["evidence_quote"], q["key_facts"]) == 1.0

    # Round-trip Markdown write -> parse -> export JSONL
    md_file = write_questions_markdown(b1, tmp_path / "rag_questions_test.md")
    parsed = parse_questions_markdown(md_file)
    assert parsed["metadata"] == b1["metadata"]
    assert parsed["questions"] == b1["questions"]
    assert parsed["rejected"] == b1["rejected"]

    jl_bench = export_questions_jsonl(parsed, tmp_path / "bench_cand.jsonl", fmt="benchmark")
    jl_lora = export_questions_jsonl(parsed, tmp_path / "lora_cand.jsonl", fmt="lora_candidate")
    assert jl_bench.is_file() and jl_bench.stat().st_size > 0
    assert jl_lora.is_file() and jl_lora.stat().st_size > 0

    # Isolation guardrails refuse writing into corpus or frozen benchmark dirs
    with pytest.raises(ValueError, match="data/raw/uet/markdown"):
        write_questions_markdown(b1, REPO_ROOT / "data/raw/uet/markdown/illegal.md")
    with pytest.raises(ValueError, match="frozen benchmark"):
        write_questions_markdown(b1, REPO_ROOT / "data/qa_benchmark/illegal.md")
