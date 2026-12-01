"""CLI tool to auto-generate, gate-validate, self-check, and export RAG questions to Markdown.

Usage:
  python scripts/generate_rag_questions.py
  python scripts/generate_rag_questions.py --count 150 --seed 20261127 --output data/generated_questions/rag_questions_20261127.md
  python scripts/generate_rag_questions.py --paraphrase --export-jsonl data/generated_questions/verified_candidates.jsonl
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from src.rag.qa_generator import RAGQuestionGenerator
from src.rag.qa_markdown import export_questions_jsonl, write_questions_markdown


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sinh bộ câu hỏi kiểm thử RAG đúng chuẩn ra một file Markdown (.md)")
    ap.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "data" / "generated_questions" / "rag_questions_20261127.md",
        help="Đường dẫn file Markdown đầu ra (ngoài data/raw/uet/markdown và data/qa_benchmark)",
    )
    ap.add_argument("--count", type=int, default=150, help="Số lượng câu hỏi đạt chuẩn cần sinh (mặc định: 150)")
    ap.add_argument("--seed", type=int, default=20261127, help="Hạt giống ngẫu nhiên đảm bảo tái lập từng byte")
    ap.add_argument("--topics", default="", help="Lọc chủ đề cách nhau dấu phẩy (vd: hoc_phi,diem_chuan,ctdt)")
    ap.add_argument("--years", default="", help="Lọc năm mục tiêu cách nhau dấu phẩy (vd: 2024,2025,2026)")
    ap.add_argument("--no-abstain", action="store_true", help="Không đưa nhóm câu hỏi âm ngoài miền (abstain) vào file")
    ap.add_argument("--paraphrase", action="store_true", help="Bật Gemini diễn đạt lại câu hỏi (có rào bảo toàn số/mã/năm)")
    ap.add_argument("--no-self-check", action="store_true", help="Bỏ qua bước tự kiểm chứng G8 bằng RAG")
    ap.add_argument("--self-check-llm", action="store_true", help="Chấm thêm chế độ chrono_rag_llm trong bước G8")
    ap.add_argument("--export-jsonl", type=Path, default=None, help="Tùy chọn xuất thêm các câu verified ra file JSONL")
    ap.add_argument("--export-format", choices=["benchmark", "lora_candidate"], default="benchmark")
    args = ap.parse_args(argv)

    topics_list = [x.strip() for x in args.topics.split(",") if x.strip()] or None
    years_list = [int(x.strip()) for x in args.years.split(",") if x.strip()] or None

    gen = RAGQuestionGenerator(repo_root=REPO_ROOT)
    bundle = gen.generate_dataset(
        count=args.count,
        seed=args.seed,
        topics=topics_list,
        years=years_list,
        include_abstain=not args.no_abstain,
        paraphrase=args.paraphrase,
        self_check=not args.no_self_check,
        self_check_llm=args.self_check_llm,
    )
    out_md = write_questions_markdown(bundle, args.output)
    counts = bundle["metadata"]["counts"]
    print(f"[qa-gen] Đã ghi file Markdown: {out_md}")
    print(
        f"[qa-gen] Tổng câu đạt G1-G7: {counts['total_accepted']} | "
        f"verified: {counts['verified']} | rag_gap: {counts['rag_gap']} | "
        f"abstain: {counts['abstain']} | rejected: {counts['rejected']}"
    )
    if args.export_jsonl:
        out_jl = export_questions_jsonl(bundle, args.export_jsonl, fmt=args.export_format)
        print(f"[qa-gen] Đã xuất JSONL ({args.export_format}): {out_jl}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
