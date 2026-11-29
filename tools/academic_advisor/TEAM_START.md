# Academic Advisor 2.0.0 — one-command startup

From the repository root after cloning or pulling main:

**Windows (CMD or PowerShell):**

```bat
.\tools\academic_advisor\start-advisor.cmd
```

**Ubuntu 24.04+ (x86-64):**

```bash
bash tools/academic_advisor/start-advisor.sh
```

The launcher checks for Python 3.11+ and Ollama, installs missing prerequisites via Windows Package Manager or Ubuntu apt and the official Ollama installer, creates the isolated venv, installs the existing pinned application dependencies, starts Ollama if needed, pulls the required planner and the Qwen3.5:4B Q4_K_M pilot advice model only if absent, probes both, verifies the pinned base GGUF and starts the advisor. The full team launcher sets the advice model to qwen3.5:4b-q4_K_M automatically; no environment variable is required. The advice tag digest must match the tested model, otherwise startup stops with an explicit error. Educational advice is experimental and may contain errors; use verified source routes for UET facts and review generated suggestions. The planner and advice use the same 4B tag; knowledge advice remains supplementary and is not a source for UET policy. No research model or evaluation is changed. Both orchestration flags are enabled automatically in the full local profile. No CUDA or API key required. Open http://127.0.0.1:8765 (browser opens automatically when available). Ctrl+C stops the advisor and processes owned by the launcher; independently running services remain running.

First launch needs Internet, a working package manager, installation permission (Windows App Installer / Ubuntu sudo), and sufficient disk/RAM. Recommended 16 GB RAM and at least 15 GB free disk; model sizes and installation requirements can vary. Ubuntu 22.04 requires a separately available Python 3.11+; other platforms are not certified. Existing installations and model tags are reused; the registry tag is not an immutable model hash. No forced upgrades, policy changes or silent offline fallback. If a prerequisite or probe fails, fix the displayed error and rerun. `--offline` / `-Offline` and `--gemini` / `-Gemini` are explicitly limited profiles, not the accepted local profile. `--no-browser` / `-NoBrowser` can be used for headless startup. Windows options use PowerShell syntax, Ubuntu options use long CLI flags.

The roster is sample data, not an official student information system. Research modes and source holds remain separate. The launcher's actual cross-platform fresh-machine installation must be verified before claiming universal compatibility.

## Final release verification

From the repository root, after the launcher has prepared the environment:

Windows PowerShell:

```powershell
$env:CHRONOREG_TEST_REPO = (Get-Location).Path
.\.venv-chronoreg-advisor\Scripts\python.exe -m unittest discover -s tools/academic_advisor -p 'test_*.py'
.\.venv-chronoreg-advisor\Scripts\python.exe tools/academic_advisor/smoke_experience.py --demo-only --output "$HOME\Downloads\ChronoReg_Release_Live.json"
```

Run the second command while the full local server is running. Ubuntu: use the launcher-created `.venv-chronoreg-advisor/bin/python` and export `CHRONOREG_TEST_REPO="$PWD"`; choose a local output path. Smoke output contains technical checks rather than a scientific benchmark. Do not publish demo student data, logs, local caches, credentials or model weights.

## Release identity and historical profiles

Use only the startup commands above for this release. `/api/knowledge/status` exposes `advisor_release` and `release_manifest_sha256`, captured when the server starts. The manifest SHA is the build identifier shared across offline and local-SLM profiles. `product_version`, `portable_revision`, `workflow_revision` and `intelligence_revision` are historical compatibility identifiers, not competing active releases. Old smoke scripts for previous profiles are historical checks, not the current release gate. Retain previous source documents and evaluation models in Git; do not merge their applicability dates or treat the product advisor as the research LoRA/RAG benchmark.
