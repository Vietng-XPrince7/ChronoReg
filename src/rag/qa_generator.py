"""Orchestrator for ChronoReg Auto Question Generation with Gates G1-G8 (`src/rag/qa_generator.py`).

Pipeline:
1. Extract deterministic `Fact`s from `InMemoryRetriever` (`qa_facts.py`)
2. Sample balanced target distribution across topics & years (2022-2026 >= 10/year)
3. Build unambiguous questions (`qa_templates.py`)
4. Optional Gemini paraphrase (`--paraphrase`) guarded by strict entity/number/code invariants
5. Validate every candidate through Gates G1 -> G7 (rejected candidates recorded with explicit reasons)
6. Self-check every accepted item with ChronoReg RAG (`mode="chrono_rag"`, Gate G8) -> `verified` vs `rag_gap`
"""
from __future__ import annotations

import json
import random
import re
import unicodedata
from pathlib import Path
from typing import Any, Callable, Sequence

from src.eval.metrics import key_fact_score, ohr_score

from .config import load_config
from .eval_adapter import InMemoryRetriever, RAGEvalAdapter
from .qa_facts import Fact, FactExtractor
from .qa_templates import build_qa_from_fact

GENERATOR_VERSION = "qa-gen-1.0"

VALID_CATEGORIES = ("active_rule", "superseded_rule", "temporal_specific", "abstain")
CATEGORY_PREFIX = {
    "active_rule": "GEN_ACT",
    "superseded_rule": "GEN_SUP",
    "temporal_specific": "GEN_TEM",
    "abstain": "GEN_ABS",
}

# Default topic shares matching Section 5 of the approved plan
DEFAULT_TOPIC_SHARES: dict[str, float] = {
    "hoc_phi": 0.25,
    "diem_chuan": 0.15,
    "ctdt": 0.25,
    "lich_hoc": 0.10,
    "hoc_bong": 0.10,
    "quy_che_nckh": 0.05,
    "ngoai_mien": 0.10,
}


def _question_key(value: str) -> str:
    s = unicodedata.normalize("NFKC", value or "").casefold()
    return re.sub(r"\s+", " ", s).strip(" .?!\t\n")


def _word_set(value: str) -> set[str]:
    return set(re.findall(r"\w+", (value or "").lower()))


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _extract_invariant_tokens(q: str) -> dict[str, set[str]]:
    """Extract numeric/code invariants that Gemini paraphrase is NEVER allowed to alter."""
    ql = unicodedata.normalize("NFKC", q)
    return {
        "numbers": set(re.findall(r"\b\d+(?:[.,]\d+)?\b", ql)),
        "qh_codes": {m.upper() for m in re.findall(r"\bQH-\d{4}\b", ql, flags=re.IGNORECASE)},
        "cn_codes": {m.upper() for m in re.findall(r"\bCN\d{1,2}\b", ql, flags=re.IGNORECASE)},
        "course_codes": {m.upper() for m in re.findall(r"\b(?:UET\.)?[A-Z]{2,4}\d{4}[A-Z]?\b", ql)},
    }


def verify_paraphrase_safety(original_q: str, paraphrased_q: str, benchmark_word_sets: list[tuple[str, set[str]]]) -> tuple[bool, str]:
    """Enforce Section 6's 4-point safety guardrail on any LLM-rewritten question."""
    cand = (paraphrased_q or "").strip()
    if not cand or len(cand) < 15 or len(cand) > 450:
        return False, "invalid_length"
    if "\n" in cand:
        cand = cand.splitlines()[0].strip()
    inv_orig = _extract_invariant_tokens(original_q)
    inv_cand = _extract_invariant_tokens(cand)
    for k in ("numbers", "qh_codes", "cn_codes", "course_codes"):
        if inv_orig[k] != inv_cand[k]:
            return False, f"invariant_mismatch:{k}"
    w_cand = _word_set(cand)
    for bid, b_words in benchmark_word_sets:
        if _jaccard(w_cand, b_words) >= 0.75:
            return False, f"benchmark_leakage:{bid}"
    return True, "ok"


def load_frozen_benchmark_questions(repo_root: Path) -> list[tuple[str, str, set[str]]]:
    """Load frozen benchmark questions to guarantee 0% benchmark leakage (Gate G6)."""
    out: list[tuple[str, str, set[str]]] = []
    seen: set[str] = set()
    for rel in ("data/qa_benchmark/benchmark.jsonl", "data/benchmark/uet_regulation_benchmark.json"):
        p = repo_root / rel
        if not p.is_file():
            continue
        if p.suffix == ".jsonl":
            rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
        else:
            data = json.loads(p.read_text(encoding="utf-8"))
            rows = data if isinstance(data, list) else data.get("items", [])
        for r in rows:
            bid = str(r.get("id", ""))
            q = str(r.get("question", ""))
            qk = _question_key(q)
            if bid and qk and qk not in seen:
                seen.add(qk)
                out.append((bid, qk, _word_set(q)))
    return out


class RAGQuestionGenerator:
    """End-to-end generator & verifier producing standards-compliant QA bundles."""

    def __init__(
        self,
        repo_root: Path | None = None,
        retriever: InMemoryRetriever | None = None,
        adapter: RAGEvalAdapter | None = None,
    ) -> None:
        self.repo_root = (repo_root or Path(__file__).resolve().parents[2]).resolve()
        self.retriever = retriever or InMemoryRetriever.from_corpus(self.repo_root)
        self.adapter = adapter or RAGEvalAdapter(self.retriever)
        self.extractor = FactExtractor(self.retriever, self.repo_root)
        self.benchmark_refs = load_frozen_benchmark_questions(self.repo_root)

    # ------------------------------------------------------------------
    # Gates G1 - G7
    # ------------------------------------------------------------------
    def validate_candidate_gates(
        self,
        cand: dict[str, Any],
        accepted_so_far: list[tuple[str, set[str]]],
    ) -> tuple[bool, str]:
        """Run Gates G1..G7. Return `(passed, failure_reason_if_any)`."""
        cat = cand.get("category")
        q = str(cand.get("question") or "").strip()
        ans = str(cand.get("ground_truth_answer") or "").strip()
        yr = cand.get("target_year")
        kfs = cand.get("key_facts")

        # G1: Schema
        if cat not in VALID_CATEGORIES:
            return False, f"G1_SCHEMA: invalid category={cat!r}"
        if not q or not ans or not cand.get("topic"):
            return False, "G1_SCHEMA: empty question/answer/topic"
        if type(yr) is not int or not (2021 <= yr <= 2027):
            return False, f"G1_SCHEMA: invalid target_year={yr!r}"
        if not isinstance(kfs, list) or not kfs or any(not str(x).strip() for x in kfs):
            return False, "G1_SCHEMA: empty key_facts"

        if cat != "abstain":
            did = str(cand.get("source_doc_id") or "").strip()
            clause = str(cand.get("source_clause") or "").strip()
            sha = str(cand.get("source_sha256") or "").strip()
            ev = str(cand.get("evidence_quote") or "").strip()

            # G2: Source provenance & SHA-256
            if not did or did not in self.retriever.doc_meta:
                return False, f"G2_PROVENANCE: unknown source_doc_id={did!r}"
            if not clause or not ev:
                return False, "G2_PROVENANCE: missing source_clause or evidence_quote"
            expected_sha, _ = self.extractor.sha_map.get(did, ("", "none"))
            if not sha or len(sha) != 64 or sha != expected_sha:
                return False, f"G2_PROVENANCE: SHA-256 mismatch for {did}"

            # G3: Verbatim key_fact grounding in evidence_quote & ground_truth_answer
            if key_fact_score(ev, kfs) < 1.0:
                return False, f"G3_GROUNDING: key_facts {kfs} not verbatim grounded in evidence_quote"
            if key_fact_score(ans, kfs) < 1.0:
                return False, "G3_GROUNDING: key_facts missing from ground_truth_answer"

            # G4: Temporal consistency
            doc_meta = self.retriever.doc_meta[did]
            doc_yr = int(doc_meta.get("start_year") or 0)
            if doc_yr > 0 and yr != doc_yr:
                return False, f"G4_TEMPORAL: target_year={yr} != doc start_year={doc_yr}"
            if cat == "active_rule" and not doc_meta.get("is_active", True):
                return False, f"G4_TEMPORAL: active_rule cites superseded doc {did}"
            if cat in ("temporal_specific", "superseded_rule"):
                if str(yr) not in q and f"QH-{yr}" not in q:
                    return False, f"G4_TEMPORAL: {cat} question lacks explicit year {yr}"

            # G5: Outdated trap integrity
            trap = str(cand.get("outdated_trap_answer") or "").strip()
            if cat == "superseded_rule" and not trap:
                return False, "G5_TRAP: superseded_rule requires non-empty outdated_trap_answer"
            if did in self.retriever.supersedes_map and cat == "active_rule" and not trap:
                return False, "G5_TRAP: active_rule superseding older doc requires outdated_trap_answer"

            # G7: Unambiguous scoping (entity + temporal qualifiers)
            ft = cand.get("fact_type", "")
            ql = q.lower()
            if ft == "course_credits" and not re.search(r"\b(?:uet\.)?[a-z]{2,4}\d{4}[a-z]?\b", ql):
                return False, "G7_AMBIGUOUS: course question lacks explicit course code"
            if ft == "cutoff_score" and ("năm 202" not in ql or "ngành" not in ql):
                return False, "G7_AMBIGUOUS: cutoff question lacks major or year"
            if ft == "calendar_span" and not re.search(r"\b202\d-202\d\b", ql):
                return False, "G7_AMBIGUOUS: calendar question lacks academic_year"
            if ft == "curriculum_credits" and "qh-20" not in ql:
                return False, "G7_AMBIGUOUS: curriculum credit question lacks QH cohort"

        # G6: Anti-leakage vs frozen benchmark (Jaccard < 0.75) & pairwise deduplication
        qk = _question_key(q)
        qw = _word_set(q)
        q_inv = _extract_invariant_tokens(q)
        for bid, b_qk, b_words in self.benchmark_refs:
            if qk == b_qk or _jaccard(qw, b_words) >= 0.75:
                return False, f"G6_LEAKAGE: overlaps benchmark {bid} (Jaccard={_jaccard(qw, b_words):.3f})"
        for prev_qk, prev_w, prev_inv in accepted_so_far:
            if qk == prev_qk:
                return False, "G6_DUPLICATE: exact duplicate question"
            if q_inv == prev_inv and _jaccard(qw, prev_w) >= 0.85:
                return False, "G6_DUPLICATE: near-duplicate of an already selected question"

        return True, ""

    # ------------------------------------------------------------------
    # Stratified Sampling across Topics & Years (2022-2026)
    # ------------------------------------------------------------------
    def _select_balanced_facts(
        self,
        all_facts: Sequence[Fact],
        count: int,
        rng: random.Random,
        topics_filter: set[str] | None = None,
        years_filter: set[int] | None = None,
        include_abstain: bool = True,
    ) -> list[Fact]:
        filtered = [
            f for f in all_facts
            if (not topics_filter or f.topic in topics_filter)
            and (not years_filter or f.target_year in years_filter or f.category == "abstain")
            and (include_abstain or f.category != "abstain")
        ]
        by_topic: dict[str, list[Fact]] = {}
        for f in filtered:
            by_topic.setdefault(f.topic, []).append(f)
        for t_list in by_topic.values():
            rng.shuffle(t_list)

        active_topics = [t for t in DEFAULT_TOPIC_SHARES if by_topic.get(t)]
        if not active_topics:
            return []

        total_weight = sum(DEFAULT_TOPIC_SHARES[t] for t in active_topics)
        quotas = {
            t: max(1, int(round(count * DEFAULT_TOPIC_SHARES[t] / total_weight)))
            for t in active_topics
        }

        selected: list[Fact] = []
        used_ids: set[str] = set()

        # Pass 1: Guarantee >= 12 items per year (2022..2026) when count >= 60 and no restrictive year filter
        min_per_year = min(12, max(2, count // 10)) if not years_filter else 2
        target_years = sorted(years_filter) if years_filter else [2022, 2023, 2024, 2025, 2026]
        year_buckets: dict[int, list[Fact]] = {y: [] for y in target_years}
        for f in filtered:
            if f.category != "abstain" and f.target_year in year_buckets:
                year_buckets[f.target_year].append(f)
        for y in target_years:
            rng.shuffle(year_buckets[y])
            taken_y = 0
            for f in year_buckets[y]:
                if taken_y >= min_per_year or len(selected) >= count:
                    break
                selected.append(f)
                used_ids.add(f.fact_id)
                if quotas.get(f.topic, 0) > 0:
                    quotas[f.topic] -= 1
                taken_y += 1

        # Pass 2: Fill remaining topic quotas
        for t in active_topics:
            need = quotas.get(t, 0)
            if need <= 0:
                continue
            for f in by_topic[t]:
                if len(selected) >= count or need <= 0:
                    break
                if f.fact_id not in used_ids:
                    selected.append(f)
                    used_ids.add(f.fact_id)
                    need -= 1

        # Pass 3: Append remaining shuffled pool so Gate G6 deduplication never starves `count`
        leftovers = [f for f in filtered if f.fact_id not in used_ids]
        rng.shuffle(leftovers)
        selected.extend(leftovers)

        return selected

    # ------------------------------------------------------------------
    # Optional Gemini Paraphrase (`--paraphrase`)
    # ------------------------------------------------------------------
    def _maybe_paraphrase_question(
        self,
        question: str,
        cfg: dict[str, Any],
        paraphrase_fn: Callable[[str], str] | None = None,
    ) -> tuple[str, bool]:
        """Rewrite question for naturalness without changing any number, year, code, or entity."""
        bench_words = [(bid, bw) for bid, _, bw in self.benchmark_refs]
        try:
            if paraphrase_fn is not None:
                rewritten = paraphrase_fn(question)
            else:
                from .generate import _chat
                llm = dict(cfg.get("llm") or {})
                sys_p = (
                    "Bạn là trợ lý biên tập câu hỏi kiểm thử tiếng Việt cho Trường ĐH Công nghệ (UET). "
                    "Hãy diễn đạt lại câu hỏi tự nhiên, ngắn gọn trong ĐÚNG 1 CÂU duy nhất. "
                    "BẮT BUỘC giữ nguyên 100% mọi con số, năm học, mã ngành (CNx), khóa (QH-xxxx), mã học phần và tên ngành."
                )
                rewritten = _chat(str(llm.get("provider", "gemini")), sys_p, question, llm)
        except Exception:
            return question, False

        rewritten_clean = (rewritten or "").strip().strip('"').splitlines()[0].strip() if rewritten else ""
        ok, _ = verify_paraphrase_safety(question, rewritten_clean, bench_words)
        if not ok:
            return question, False
        return rewritten_clean, True

    # ------------------------------------------------------------------
    # Gate G8: Self-Check by ChronoReg RAG
    # ------------------------------------------------------------------
    def _run_self_check(
        self,
        accepted_items: list[dict[str, Any]],
        check_llm: bool = False,
        cfg: dict[str, Any] | None = None,
    ) -> None:
        if not accepted_items:
            return
        bench_inputs = [{"id": it["id"], "question": it["question"]} for it in accepted_items]
        preds = self.adapter.run_benchmark(bench_inputs, mode="chrono_rag", top_k=4, cfg=cfg)
        pred_by_id = {p["id"]: p for p in preds}

        llm_by_id: dict[str, dict[str, Any]] = {}
        if check_llm:
            llm_preds = self.adapter.run_benchmark(bench_inputs, mode="chrono_rag_llm", top_k=4, cfg=cfg)
            llm_by_id = {p["id"]: p for p in llm_preds}

        for it in accepted_items:
            p = pred_by_id.get(it["id"], {})
            pred_ans = str(p.get("predicted_answer") or "")
            cited = list(p.get("cited_doc_ids") or [])
            pred_yr = p.get("as_of_year")

            if it["category"] == "abstain":
                is_abstained = (not cited) and ("không tìm thấy thông tin" in pred_ans.lower())
                label = "verified" if is_abstained else "rag_gap"
                kf = 1.0 if is_abstained else 0.0
                doc_ok = is_abstained
                ohr = 0.0 if is_abstained else 1.0
            else:
                kf = round(float(key_fact_score(pred_ans, it["key_facts"])), 4)
                src_did = it["source_doc_id"]
                paired_new = it.get("paired_newer_doc_id") or ""
                src_prog = self.retriever.doc_meta.get(src_did, {}).get("program_name_vi", "")
                cited_progs = {self.retriever.doc_meta.get(c, {}).get("program_name_vi", "") for c in cited}
                doc_ok = (
                    src_did in cited
                    or (bool(paired_new) and paired_new in cited)
                    or (it["topic"] == "ctdt" and bool(src_prog) and src_prog in cited_progs)
                )
                ohr = round(
                    float(ohr_score(pred_ans, it.get("outdated_trap_answer"), it["category"], it["target_year"], pred_yr)),
                    4,
                )
                label = "verified" if (kf == 1.0 and doc_ok and ohr == 0.0) else "rag_gap"

            check_rec: dict[str, Any] = {
                "label": label,
                "key_fact_score": kf,
                "doc_matched": bool(doc_ok),
                "ohr": ohr,
                "cited_doc_ids": cited,
                "rag_answer": pred_ans[:360],
            }
            if check_llm and it["id"] in llm_by_id:
                lp = llm_by_id[it["id"]]
                check_rec["llm_used"] = bool(lp.get("llm_used"))
                check_rec["llm_answer_origin"] = lp.get("answer_origin", "")
            it["rag_check"] = check_rec

    # ------------------------------------------------------------------
    # Public Generation Entrypoint
    # ------------------------------------------------------------------
    def generate_dataset(
        self,
        count: int = 150,
        seed: int = 20261127,
        topics: Sequence[str] | None = None,
        years: Sequence[int] | None = None,
        include_abstain: bool = True,
        paraphrase: bool = False,
        paraphrase_fn: Callable[[str], str] | None = None,
        self_check: bool = True,
        self_check_llm: bool = False,
        generated_at: str = "deterministic",
        extra_candidates: Sequence[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Generate a complete, validated, self-checked QA bundle ready for Markdown serialization."""
        rng = random.Random(seed)
        cfg = load_config() or {}
        all_facts = self.extractor.extract_all()

        topics_set = {t.strip() for t in topics if t.strip()} if topics else None
        years_set = {int(y) for y in years} if years else None

        ordered_facts = self._select_balanced_facts(
            all_facts,
            count=count,
            rng=rng,
            topics_filter=topics_set,
            years_filter=years_set,
            include_abstain=include_abstain,
        )

        accepted: list[dict[str, Any]] = []
        rejected: list[dict[str, Any]] = []
        accepted_keys: list[tuple[str, set[str], dict[str, set[str]]]] = []
        cat_counters: dict[str, int] = {k: 0 for k in VALID_CATEGORIES}

        raw_candidates: list[dict[str, Any]] = list(extra_candidates or [])
        for f in ordered_facts:
            raw_candidates.append(build_qa_from_fact(f, rng))

        for raw_idx, cand in enumerate(raw_candidates, start=1):
            if len(accepted) >= count:
                break
            if paraphrase and cand.get("category") != "abstain":
                new_q, used_para = self._maybe_paraphrase_question(
                    cand["question"], cfg=cfg, paraphrase_fn=paraphrase_fn
                )
                cand["question"] = new_q
                cand["paraphrased"] = used_para
            else:
                cand["paraphrased"] = False

            ok, reason = self.validate_candidate_gates(cand, accepted_keys)
            if not ok:
                rejected.append({
                    "candidate_ref": cand.get("fact_id") or f"cand_{raw_idx:04d}",
                    "question": cand.get("question", ""),
                    "source_doc_id": cand.get("source_doc_id", ""),
                    "reason": reason,
                })
                continue

            cat = cand["category"]
            cat_counters[cat] += 1
            qid = f"{CATEGORY_PREFIX[cat]}_{cat_counters[cat]:04d}"
            item_record: dict[str, Any] = {
                "id": qid,
                "category": cat,
                "topic": cand["topic"],
                "target_year": cand["target_year"],
                "question": cand["question"],
                "ground_truth_answer": cand["ground_truth_answer"],
                "key_facts": cand["key_facts"],
                "outdated_trap_answer": cand.get("outdated_trap_answer", ""),
                "source_doc_id": cand.get("source_doc_id", ""),
                "source_clause": cand.get("source_clause", ""),
                "source_sha256": cand.get("source_sha256", ""),
                "evidence_quote": cand.get("evidence_quote", ""),
                "sha_tier": cand.get("sha_tier", "none"),
                "review_status": "candidate",
                "paraphrased": bool(cand.get("paraphrased", False)),
            }
            if cand.get("paired_newer_doc_id"):
                item_record["paired_newer_doc_id"] = cand["paired_newer_doc_id"]
            accepted.append(item_record)
            accepted_keys.append((
                _question_key(cand["question"]),
                _word_set(cand["question"]),
                _extract_invariant_tokens(cand["question"]),
            ))

        if self_check:
            self._run_self_check(accepted, check_llm=self_check_llm, cfg=cfg)
        else:
            for it in accepted:
                it["rag_check"] = {"label": "unchecked", "key_fact_score": None, "cited_doc_ids": []}

        verified_cnt = sum(1 for x in accepted if x.get("rag_check", {}).get("label") == "verified")
        gap_cnt = sum(1 for x in accepted if x.get("rag_check", {}).get("label") == "rag_gap")
        abstain_cnt = sum(1 for x in accepted if x["category"] == "abstain")

        return {
            "metadata": {
                "schema": "chronoreg-generated-questions/v1",
                "generated_at": generated_at,
                "generator_version": GENERATOR_VERSION,
                "seed": seed,
                "corpus_fingerprint": self.extractor.corpus_fingerprint,
                "counts": {
                    "total_accepted": len(accepted),
                    "verified": verified_cnt,
                    "rag_gap": gap_cnt,
                    "rejected": len(rejected),
                    "abstain": abstain_cnt,
                },
                "review_status": "candidate",
            },
            "questions": accepted,
            "rejected": rejected,
        }
