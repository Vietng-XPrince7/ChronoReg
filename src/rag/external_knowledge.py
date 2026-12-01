"""Supplementary knowledge base outside the formal UET regulation Markdown corpus.

Used ONLY when the primary versioned RAG corpus (`data/raw/uet/markdown/`) has no matching
verified regulation for a user's question and LLM / open-world mode (`chrono_rag_llm`) is active.
Never indexed into `InMemoryRetriever` so strict regulation benchmarks (`chrono_rag`) stay 100% pure.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from .lexicon import _GROUNDING_GENERIC_WORDS, _normalize_for_match, _normalize_query_typos, _tokenize

_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EXTERNAL_KB_PATH = _REPO_ROOT / "data" / "external_knowledge" / "uet_extended_kb.json"

_KB_CACHE: dict[Path, list[dict[str, Any]]] = {}


def load_external_kb(kb_path: Path | None = None) -> list[dict[str, Any]]:
    """Load and pre-tokenize entries from `data/external_knowledge/uet_extended_kb.json`."""
    path = (kb_path or DEFAULT_EXTERNAL_KB_PATH).resolve()
    if path in _KB_CACHE:
        return _KB_CACHE[path]
    if not path.is_file():
        return []
    raw_items = json.loads(path.read_text(encoding="utf-8"))
    entries: list[dict[str, Any]] = []
    for item in raw_items:
        if not isinstance(item, dict) or not item.get("content"):
            continue
        title = str(item.get("title", "")).strip()
        content = str(item.get("content", "")).strip()
        kws = [str(k).strip() for k in (item.get("keywords") or []) if str(k).strip()]
        full_blob = f"{title} {' '.join(kws)} {content}"
        uni_set = set(_tokenize(full_blob, include_bigrams=False, expand_synonyms=True))
        bi_set = {t for t in _tokenize(full_blob, include_bigrams=True, expand_synonyms=True) if "_" in t}
        kw_norms = [_normalize_for_match(k) for k in kws if _normalize_for_match(k)]
        entries.append({
            "id": str(item.get("id", "ext-kb")),
            "title": title,
            "topic": str(item.get("topic", "external_kb")),
            "keywords": kws,
            "content": content,
            "_uni": uni_set,
            "_bi": bi_set,
            "_kw_norms": kw_norms,
        })
    _KB_CACHE[path] = entries
    return entries


_EXT_STOPWORDS = {
    "giải", "thích", "ngắn", "gọn", "khác", "nhau", "giữa", "như", "thế", "nào",
    "cho", "với", "hay", "hoặc", "của", "trong", "ngoài", "trên", "dưới", "khi",
    "nên", "cần", "phải", "được", "không", "bao", "nhiêu", "mấy", "sao", "vậy",
    "hiện", "nay", "hôm", "năm", "tháng", "ngày", "một", "hai", "các", "những",
}


def search_external_kb(
    question: str,
    top_k: int = 3,
    min_score: float = 5.5,
    kb_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Retrieve matching supplementary KB entries when primary regulation corpus abstains."""
    entries = load_external_kb(kb_path)
    if not entries or not question or not question.strip():
        return []

    q_clean = _normalize_query_typos(question)
    q_norm = _normalize_for_match(q_clean)
    q_uni = [
        t for t in _tokenize(q_clean, include_bigrams=False, expand_synonyms=True)
        if t not in _GROUNDING_GENERIC_WORDS and t not in _EXT_STOPWORDS and len(t) >= 2
    ]
    q_bi = [
        t for t in _tokenize(q_clean, include_bigrams=True, expand_synonyms=True)
        if "_" in t
    ]

    n_docs = max(1, len(entries))
    df: dict[str, int] = {}
    for ent in entries:
        for t in ent["_uni"]:
            df[t] = df.get(t, 0) + 1

    q_uni_unique = set(q_uni)
    scored: list[tuple[float, dict[str, Any]]] = []
    for ent in entries:
        score = 0.0
        matched_kw = 0
        matched_uni = 0
        for kw in ent["_kw_norms"]:
            if f" {kw} " in f" {q_norm} ":
                score += 5.0 + 0.8 * len(kw.split())
                matched_kw += 1
        for t in q_uni_unique:
            if t in ent["_uni"]:
                idf = math.log(1.0 + (n_docs - df.get(t, 0) + 0.5) / (df.get(t, 0) + 0.5)) + 1.0
                score += idf
                matched_uni += 1
        for b in set(q_bi):
            if b in ent["_bi"]:
                score += 2.4

        has_strong_overlap = matched_kw >= 1 or (
            matched_uni >= 2 and (matched_uni / max(1, len(q_uni_unique))) >= 0.34
        )
        if has_strong_overlap and score >= min_score:
            scored.append((score, ent))

    scored.sort(key=lambda x: x[0], reverse=True)
    results: list[dict[str, Any]] = []
    for sc, ent in scored[:top_k]:
        results.append({
            "id": ent["id"],
            "title": ent["title"],
            "topic": ent["topic"],
            "content": ent["content"],
            "score": round(sc, 2),
        })
    return results
