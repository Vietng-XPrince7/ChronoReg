"""Dựng prompt và SINH câu trả lời từ các đoạn văn bản đã truy xuất.

provider (trong configs/rag.yaml, mục llm):
  gemini     gọi Google Gemini API (đặt GEMINI_API_KEY trong file .env hoặc biến môi trường; không bắt buộc cài SDK ngoài)
  none       không dùng LLM: chỉ in lại các đoạn tìm được (để kiểm tra truy xuất)
  local      model chạy trên máy qua transformers (vd Qwen/Qwen2.5-1.5B-Instruct), không cần khóa API
  anthropic  gọi API của Anthropic (cần pip install anthropic và biến môi trường ANTHROPIC_API_KEY)
RAG không cần "huấn luyện": truy xuất đưa đúng đoạn văn bản, LLM đọc rồi tự viết câu trả lời.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from .versioning import VersionPlan

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DOTENV_LOADED = False


def load_dotenv_if_present(dotenv_path: Path | None = None) -> None:
    """Load key=value pairs from repo .env into os.environ (handles UTF-8 BOM from PowerShell Set-Content)."""
    global _DOTENV_LOADED
    if dotenv_path is None and (_DOTENV_LOADED or "PYTEST_CURRENT_TEST" in os.environ):
        return
    env_file = dotenv_path or (_REPO_ROOT / ".env")
    if env_file.is_file():
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file, override=False, encoding="utf-8-sig")
        except Exception:
            for raw_line in env_file.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
                line = raw_line.strip().lstrip("\ufeff")
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip().lstrip("\ufeff").removeprefix("export ").strip()
                v = v.strip().strip("'\"")
                if k and k not in os.environ:
                    os.environ[k] = v
    if dotenv_path is None:
        _DOTENV_LOADED = True


_PLACEHOLDER_KEYS = {
    "your_gemini_api_key_here",
    "dan_api_key_cua_ban_vao_day",
    "dán_api_key_của_bạn_vào_đây",
    "paste_your_api_key_here",
}


def _is_usable_api_key(val: str, *, min_len: int = 12) -> bool:
    s = val.strip()
    if not s or len(s) < min_len:
        return False
    if s.lower() in _PLACEHOLDER_KEYS:
        return False
    # Real API keys are printable ASCII without spaces
    return s.isascii() and not any(ch.isspace() for ch in s)


def resolve_deepseek_api_key(llm: dict | None = None) -> str:
    """Resolve DeepSeek / OpenAI-compatible sk-... API key from config or environment/.env."""
    load_dotenv_if_present()
    cfg_llm = llm or {}
    if cfg_llm.get("api_key"):
        explicit = str(cfg_llm["api_key"]).strip()
        if _is_usable_api_key(explicit, min_len=8) and explicit.startswith("sk-") and not explicit.startswith("sk-ant-"):
            return explicit
    env_name = str(cfg_llm.get("api_key_env") or "").strip()
    for candidate in (env_name, "DEEPSEEK_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY"):
        if not candidate:
            continue
        val = os.environ.get(candidate, "").strip()
        if _is_usable_api_key(val) and val.startswith("sk-") and not val.startswith("sk-ant-"):
            return val
    return ""


def resolve_gemini_api_key(llm: dict | None = None) -> str:
    """Resolve Gemini (or compatible sk-... DeepSeek) API key from explicit config or environment/.env."""
    load_dotenv_if_present()
    cfg_llm = llm or {}
    if cfg_llm.get("api_key") and _is_usable_api_key(str(cfg_llm["api_key"]), min_len=4):
        return str(cfg_llm["api_key"]).strip()
    env_name = str(cfg_llm.get("api_key_env") or "GEMINI_API_KEY").strip()
    for candidate in (env_name, "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = os.environ.get(candidate, "").strip()
        if _is_usable_api_key(val):
            return val
    return ""


def has_llm_credentials(cfg: dict | None = None) -> bool:
    """Return True if the configured cloud LLM provider has a usable API key."""
    load_dotenv_if_present()
    llm = (cfg or {}).get("llm") or {}
    provider = str(llm.get("provider", "gemini")).lower()
    if provider in ("deepseek", "openai"):
        return bool(resolve_deepseek_api_key(llm))
    if provider in ("gemini", "google"):
        return bool(resolve_gemini_api_key(llm))
    if provider == "anthropic":
        return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())
    return provider == "local"

SYSTEM = (
    "Bạn là trợ lý hỏi đáp quy chế của Trường Đại học Công nghệ (UET, ĐHQGHN). "
    "Trả lời bằng tiếng Việt, ngắn gọn, đúng trọng tâm, bằng lời của bạn (không chép nguyên đoạn văn bản).\n"
    "Quy tắc:\n"
    "1. Chỉ dùng thông tin trong phần NGỮ CẢNH. Không suy đoán, không dùng kiến thức ngoài.\n"
    "2. Số tiền, điểm chuẩn, số tín chỉ, tỷ lệ, ngày tháng phải giữ nguyên chính xác như trong ngữ cảnh (không tự nhân/chia sinh thêm con số mới).\n"
    "3. Nêu rõ văn bản (hoặc Điều) và năm học mà bạn dựa vào.\n"
    "4. Nếu ngữ cảnh có nhiều năm học khác nhau, nêu từng năm học và chỉ rõ quy định nào áp dụng "
    "cho năm học được hỏi; không lấy mức của năm này để trả lời cho năm khác.\n"
    "5. Đoạn ghi \"(chưa duyệt)\" chưa được xác minh: nếu dùng thì nói rõ.\n"
    "6. Nếu ngữ cảnh không đủ để trả lời, chỉ nói: "
    "\"Không tìm thấy thông tin này trong các văn bản được cung cấp.\""
)


def _header(m: dict) -> str:
    year = f"năm học {m['academic_year']}" if m["academic_year"] else "chưa xác định năm học"
    note = "" if m["year_status"] == "verified" else " (chưa duyệt)"
    dieu = f" - {m['dieu_so']}" if m.get("dieu_so") else ""
    return f"{m['doc_id']}{dieu} - {year}{note}"


def _scope(plan: VersionPlan) -> str:
    if plan.mode == "latest":
        return ("Chỉ xét quy định mới nhất trong dữ liệu"
                + (f" (các năm học: {plan.label()})." if plan.all_years() else "."))
    if plan.mode == "year" and plan.all_years():
        return f"Chỉ xét quy định của năm học {plan.label()}."
    return ("Ngữ cảnh có thể gồm nhiều năm học. Nêu rõ từng năm học và "
            "quy định nào cũ, quy định nào mới.")


def build_user(question: str, hits: list[dict], plan: VersionPlan,
               max_hits: int = 4, max_chars: int = 1200) -> str:
    """Phần người dùng của prompt: phạm vi năm học + ngữ cảnh (phân nhóm theo năm khi đa phiên bản) + câu hỏi."""
    selected = hits[:max_hits]
    distinct_years = list(dict.fromkeys(h["metadata"].get("academic_year") or "" for h in selected))
    if len(distinct_years) > 1 or len(plan.all_years()) > 1:
        year_order = [f"{y}-{y + 1}" for y in plan.all_years()]
        rank = {ay: i for i, ay in enumerate(year_order)}
        ordered = sorted(
            enumerate(selected),
            key=lambda pair: (rank.get(pair[1]["metadata"].get("academic_year") or "", len(rank)), pair[0]),
        )
        blocks: list[str] = []
        last_ay = None
        for idx, (_, h) in enumerate(ordered, 1):
            ay = h["metadata"].get("academic_year") or "chưa rõ năm học"
            if ay != last_ay:
                blocks.append(f"--- NĂM HỌC {ay} ---")
                last_ay = ay
            blocks.append(f"[{idx}] {_header(h['metadata'])}\n{h['document'][:max_chars]}")
        ctx = "\n\n".join(blocks)
    else:
        ctx = "\n\n".join(
            f"[{i}] {_header(h['metadata'])}\n{h['document'][:max_chars]}"
            for i, h in enumerate(selected, 1)
        )
    return f"{_scope(plan)}\n\n=== NGỮ CẢNH ===\n{ctx}\n\n=== CÂU HỎI ===\n{question}\n\n=== TRẢ LỜI ==="


def build_prompt(question: str, hits: list[dict], plan: VersionPlan) -> str:
    return f"{SYSTEM}\n\n{build_user(question, hits, plan)}"


_local: dict = {}


def _local_chat(system: str, user: str, llm: dict) -> str:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    name = llm["model"]
    if name not in _local:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        tok = AutoTokenizer.from_pretrained(name)
        model = AutoModelForCausalLM.from_pretrained(
            name, torch_dtype=torch.float16 if device == "cuda" else torch.float32).to(device).eval()
        _local[name] = (tok, model, device)
    tok, model, device = _local[name]
    text = tok.apply_chat_template(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=llm.get("max_new_tokens", 400),
                             do_sample=False, repetition_penalty=1.05)
    return tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def _anthropic_chat(system: str, user: str, llm: dict) -> str:
    import anthropic

    msg = anthropic.Anthropic().messages.create(
        model=llm["model"], max_tokens=llm.get("max_new_tokens", 600), system=system,
        messages=[{"role": "user", "content": user}])
    return "".join(b.text for b in msg.content if b.type == "text").strip()


_FALLBACK_GEMINI_MODELS = (
    "gemini-3-flash-preview",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash",
)


def _build_gemini_gen_config(model_name: str, temperature: float, max_tokens: int, llm: dict) -> dict:
    is_pro_thinking = "2.5-pro" in model_name or ("pro" in model_name and "1.5" not in model_name)
    effective_max_tokens = max(max_tokens, 2048) if is_pro_thinking else max_tokens
    gen_cfg: dict = {
        "temperature": temperature,
        "maxOutputTokens": effective_max_tokens,
    }
    # Flash-lite 3.x and Gemma models do not accept thinkingConfig; standard Flash 2.5/3.x and Pro do
    if "flash-lite" in model_name or "gemma" in model_name:
        return gen_cfg
    if model_name.startswith("gemini-2.5-flash") or model_name in ("gemini-3-flash-preview", "gemini-3.8-flash"):
        gen_cfg["thinkingConfig"] = {"thinkingBudget": int(llm.get("thinking_budget", 0))}
    elif is_pro_thinking:
        gen_cfg["thinkingConfig"] = {"thinkingBudget": int(llm.get("thinking_budget", 512))}
    return gen_cfg


def _gemini_rest_single(
    url: str,
    api_key: str,
    system: str,
    user: str,
    gen_cfg: dict,
    timeout_s: float,
) -> str:
    payload = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": gen_cfg,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini API không trả về ứng viên nào: {data}")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text_parts = [str(p.get("text", "")) for p in parts if not p.get("thought") and p.get("text")]
    return "".join(text_parts).strip()


def _deepseek_chat(
    system: str,
    user: str,
    llm: dict,
    *,
    api_key_override: str | None = None,
) -> str:
    """Call DeepSeek OpenAI-compatible Chat Completions API (https://api.deepseek.com/chat/completions)."""
    api_key = (api_key_override or resolve_deepseek_api_key(llm)).strip()
    if not api_key:
        raise RuntimeError(
            "Chưa cấu hình DEEPSEEK_API_KEY (hoặc GEMINI_API_KEY=sk-...). "
            "Hãy đặt khóa trong file .env ở thư mục gốc."
        )
    cfg_model = str(llm.get("model") or "").strip()
    env_ds_model = os.environ.get("DEEPSEEK_MODEL", "").strip()
    env_gem_model = os.environ.get("GEMINI_MODEL", "").strip()
    if llm.get("model_explicit") and cfg_model and not cfg_model.lower().startswith("gemini"):
        model_name = cfg_model
    elif env_ds_model:
        model_name = env_ds_model
    elif env_gem_model and not env_gem_model.lower().startswith("gemini"):
        model_name = env_gem_model
    elif cfg_model and not cfg_model.lower().startswith("gemini"):
        model_name = cfg_model
    else:
        model_name = "deepseek-chat"

    base_url = str(
        llm.get("base_url")
        or os.environ.get("DEEPSEEK_BASE_URL")
        or "https://api.deepseek.com"
    ).rstrip("/")
    url = base_url if base_url.endswith("/chat/completions") else f"{base_url}/chat/completions"
    max_tokens = int(llm.get("max_new_tokens", 800))
    temperature = float(llm.get("temperature", 0.1))
    timeout_s = float(llm.get("timeout_seconds", 35.0))

    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="ignore")[:300]
        raise RuntimeError(f"DeepSeek API HTTP {exc.code} ({model_name}): {err_body}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        reason = getattr(exc, "reason", str(exc))
        raise RuntimeError(f"Không kết nối được DeepSeek API ({model_name}): {reason}") from exc

    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError(f"DeepSeek API không trả về ứng viên nào: {data}")
    content = ((choices[0].get("message") or {}).get("content") or "").strip()
    return content


def _gemini_chat(system: str, user: str, llm: dict) -> str:
    """Call Google Gemini API (or transparently route sk-... keys to DeepSeek API)."""
    api_key = resolve_gemini_api_key(llm)
    if not api_key:
        raise RuntimeError(
            "Chưa cấu hình GEMINI_API_KEY / DEEPSEEK_API_KEY. Hãy tạo file .env ở thư mục gốc (xem .env.example) "
            "hoặc đặt biến môi trường: $env:GEMINI_API_KEY='...'"
        )
    if api_key.startswith("sk-") and not api_key.startswith("sk-ant-"):
        return _deepseek_chat(system, user, llm, api_key_override=api_key)
    cfg_model = str(llm.get("model") or "").strip()
    env_model = os.environ.get("GEMINI_MODEL", "").strip()
    if llm.get("model_explicit") and cfg_model:
        primary_model = cfg_model
    elif env_model and not env_model.lower().startswith("deepseek"):
        primary_model = env_model
    else:
        primary_model = cfg_model or "gemini-3-flash-preview"
    if primary_model.startswith("models/"):
        primary_model = primary_model.removeprefix("models/")
    max_tokens = int(llm.get("max_new_tokens", 800))
    temperature = float(llm.get("temperature", 0.1))
    timeout_s = float(llm.get("timeout_seconds", 25.0))
    is_vertex_express = bool(llm.get("vertexai")) or os.environ.get("GEMINI_VERTEXAI", "").strip() == "1"

    candidate_models: list[str] = [primary_model]
    if llm.get("enable_model_fallback", True):
        for fb_model in _FALLBACK_GEMINI_MODELS:
            if fb_model not in candidate_models:
                candidate_models.append(fb_model)

    last_err: Exception | None = None
    for idx, model_name in enumerate(candidate_models):
        gen_cfg = _build_gemini_gen_config(model_name, temperature, max_tokens, llm)
        if is_vertex_express:
            url = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model_name}:generateContent"
        else:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        try:
            # Prefer google-genai SDK on first attempt if installed and not forced REST
            if idx == 0:
                try:
                    from google import genai  # type: ignore[import-not-found]
                    from google.genai import types  # type: ignore[import-not-found]

                    client = (
                        genai.Client(vertexai=True, api_key=api_key)
                        if is_vertex_express
                        else genai.Client(api_key=api_key)
                    )
                    cfg_kwargs: dict = {
                        "system_instruction": system,
                        "temperature": temperature,
                        "max_output_tokens": gen_cfg["maxOutputTokens"],
                    }
                    if "thinkingConfig" in gen_cfg and hasattr(types, "ThinkingConfig"):
                        cfg_kwargs["thinking_config"] = types.ThinkingConfig(
                            thinking_budget=gen_cfg["thinkingConfig"]["thinkingBudget"]
                        )
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=user,
                        config=types.GenerateContentConfig(**cfg_kwargs),
                    )
                    return (resp.text or "").strip()
                except ImportError:
                    pass
            return _gemini_rest_single(url, api_key, system, user, gen_cfg, timeout_s)
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")[:300]
            last_err = RuntimeError(f"Gemini API HTTP {exc.code} ({model_name}): {err_body}")
            # 401/403 means invalid key or disabled project -> fail fast; 404/429/500/503 -> try fallback model
            if exc.code in (401, 403):
                raise last_err from exc
            continue
        except (urllib.error.URLError, TimeoutError) as exc:
            reason = getattr(exc, "reason", str(exc))
            last_err = RuntimeError(f"Không kết nối được Gemini API ({model_name}): {reason}")
            continue

    assert last_err is not None
    raise last_err


def _chat(provider: str, system: str, user: str, llm: dict) -> str:
    prov = provider.lower().strip()
    if prov in ("deepseek", "openai"):
        return _deepseek_chat(system, user, llm)
    if prov in ("gemini", "google"):
        return _gemini_chat(system, user, llm)
    if prov == "local":
        return _local_chat(system, user, llm)
    if prov == "anthropic":
        return _anthropic_chat(system, user, llm)
    raise ValueError(f"llm.provider không hợp lệ: {provider!r} (none | gemini | deepseek | local | anthropic)")


def generate(question: str, hits: list[dict], plan: VersionPlan, cfg: dict) -> str:
    llm = cfg.get("llm", {})
    provider = llm.get("provider", "none")
    if provider == "none":
        # không LLM: trả thẳng các đoạn tìm được để kiểm tra truy xuất/phiên bản
        return "\n\n".join(f"[{_header(h['metadata'])}]\n{h['document'][:600]}" for h in hits[:2])
    user = build_user(question, hits, plan, llm.get("max_hits", 4), llm.get("max_context_chars", 2000))
    return _chat(provider, SYSTEM, user, llm)


SYSTEM_BEYOND_CORPUS = (
    "Bạn là trợ lý tư vấn học tập & tri thức mở rộng thông minh của hệ thống ChronoReg (UET - ĐHQGHN). "
    "Câu hỏi hiện tại của người dùng KHÔNG nằm trong kho 158 văn bản quy chế chính thức của project.\n"
    "Quy tắc bắt buộc:\n"
    "1. Dòng đầu tiên luôn mở đầu ngắn gọn bằng nhãn minh bạch: "
    "\"[Ngoài dữ liệu văn bản quy chế trong project — Tri thức mở rộng & Gemini AI]\"\n"
    "2. Nếu phần TRI THỨC MỞ RỘNG THAM KHẢO có thông tin liên quan, hãy kết hợp thông tin đó với kiến thức chuẩn xác của bạn "
    "để viết câu trả lời tự nhiên, mạch lạc, hữu ích bằng tiếng Việt.\n"
    "3. Nếu câu hỏi thuộc chủ đề hoàn toàn ngoài phạm vi UET (kiến thức chung, lập trình, định hướng nghề nghiệp, trường khác, đời sống...), "
    "hãy tự sinh câu trả lời hợp lý, chính xác, trực diện và dễ hiểu cho người hỏi.\n"
    "4. Tuyệt đối KHÔNG tự bịa số hiệu Quyết định nội bộ UET (như QĐ xxxx/QĐ-ĐHCN) khi không có văn bản gốc; "
    "với các mức phí/điểm chuẩn thay đổi theo từng năm không nằm trong dữ liệu xác thực, hãy nêu nguyên tắc hoặc khoảng tham khảo hợp lý và khuyên tra cứu cổng thông tin chính thức."
)


def generate_beyond_corpus(
    question: str,
    external_hits: list[dict],
    cfg: dict,
) -> str:
    """Generate a helpful Vietnamese answer via Gemini/LLM when primary project data has no match."""
    llm = cfg.get("llm", {})
    provider = str(llm.get("provider", "gemini")).lower().strip()
    if provider == "none":
        if external_hits:
            top = external_hits[0]
            return (
                "[Ngoài dữ liệu văn bản quy chế trong project — Tri thức mở rộng]\n"
                f"[{top['title']}] {top['content']}"
            )
        return "Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có."

    if external_hits:
        kb_blocks = "\n\n".join(
            f"[{i + 1}] ({h['id']} - {h['title']})\n{h['content']}"
            for i, h in enumerate(external_hits[:3])
        )
        user_prompt = (
            "=== GHI CHÚ HỆ THỐNG ===\n"
            "Kho văn bản quy chế chính thức của project không có điều khoản trực tiếp cho câu hỏi này, "
            "nhưng Bộ tri thức mở rộng có các mục tham khảo sau:\n\n"
            f"=== TRI THỨC MỞ RỘNG THAM KHẢO ===\n{kb_blocks}\n\n"
            f"=== CÂU HỎI ===\n{question}\n\n"
            "=== TRẢ LỜI ==="
        )
    else:
        user_prompt = (
            "=== GHI CHÚ HỆ THỐNG ===\n"
            "Câu hỏi này nằm ngoài kho văn bản quy chế nội bộ và bộ tri thức cố định của project. "
            "Hãy sử dụng kiến thức tổng hợp của bạn để trả lời hợp lý, chính xác, hữu ích bằng tiếng Việt.\n\n"
            f"=== CÂU HỎI ===\n{question}\n\n"
            "=== TRẢ LỜI ==="
        )
    ans = _chat(provider, SYSTEM_BEYOND_CORPUS, user_prompt, llm).strip()
    if ans and "Ngoài dữ liệu" not in ans[:120]:
        ans = f"[Ngoài dữ liệu văn bản quy chế trong project — Tri thức mở rộng & Gemini AI]\n{ans}"
    return ans


SYSTEM_COMPARE_ARBITER = (
    "Bạn là bộ thẩm định & chọn lọc câu trả lời thông minh của hệ thống ChronoReg (UET - ĐHQGHN).\n"
    "Nhiệm vụ của bạn:\n"
    "1. Đọc kỹ CÂU HỎI của người dùng.\n"
    "2. Xem xét **PHƯƠNG ÁN A (Từ dữ liệu nội bộ trong project)**.\n"
    "3. Dựa trên **TRI THỨC MỞ RỘNG THAM KHẢO** và kiến thức chuyên môn chuẩn xác của bạn, dựng **PHƯƠNG ÁN B (Tri thức ngoài / Kết hợp mở rộng)**.\n"
    "4. So sánh công tâm hai phương án theo 3 tiêu chí: (a) Độ đầy đủ (có bị sót nhiều môn học, nhóm tự chọn, giai đoạn khóa học hay bước thực hiện không?), "
    "(b) Độ chính xác thực tế tại UET (giữ nguyên mọi mã học phần, số tín chỉ có thật trong dữ liệu nội bộ; tuyệt đối không bịa số hiệu Quyết định), "
    "(c) Độ rõ ràng, có cấu trúc dễ theo dõi.\n"
    "5. Chọn cái TỐT HƠN (DATA nếu Phương án A đã đầy đủ và chính xác hơn; EXTERNAL nếu dữ liệu nội bộ quá sơ sài/lạc đề và tri thức ngoài tốt hơn hẳn; "
    "HYBRID nếu kết hợp dữ liệu gốc trong project với tri thức mở rộng cho câu trả lời đầy đủ, vượt trội nhất).\n\n"
    "ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (giữ đúng 3 dòng mở đầu rồi mới đến nội dung câu trả lời):\n"
    "WINNER: <DATA hoặc EXTERNAL hoặc HYBRID>\n"
    "REASON: <1 câu ngắn gọn giải thích vì sao phương án này tốt hơn>\n"
    "---\n"
    "<Nội dung câu trả lời tốt nhất bằng tiếng Việt. Nếu WINNER là EXTERNAL hoặc HYBRID, dòng đầu tiên của câu trả lời ghi rõ nhãn: "
    "\"[Đã đối chiếu Data nội bộ & Tri thức mở rộng Gemini — Chọn phương án đầy đủ hơn]\">"
)


def compare_and_select_answer(
    question: str,
    data_answer: str,
    data_context: str,
    external_hits: list[dict],
    cfg: dict,
) -> tuple[str, str, str]:
    """Compare in-project data answer against external KB + Gemini knowledge and return (best_answer, winner, reason).

    `winner` is one of: `"project_corpus"`, `"external_preferred"`, `"hybrid_data_and_external"`.
    """
    llm = dict(cfg.get("llm") or {})
    provider = str(llm.get("provider", "gemini")).lower().strip()
    if provider == "none":
        return data_answer, "project_corpus", "provider=none"

    llm["max_new_tokens"] = max(int(llm.get("max_new_tokens", 1024)), 1536)
    ext_block = (
        "\n\n".join(
            f"[{i + 1}] ({h['id']} - {h['title']})\n{h['content']}"
            for i, h in enumerate(external_hits[:3])
        )
        if external_hits
        else "(Không có mục cố định trong uet_extended_kb.json — hãy đối chiếu với kiến thức chuyên ngành đại học của bạn)"
    )

    user_prompt = (
        f"=== CÂU HỎI ===\n{question}\n\n"
        f"=== PHƯƠNG ÁN A (TỪ DATA TRONG PROJECT) ===\n{data_answer}\n\n"
        f"=== NGỮ CẢNH GỐC TRONG DATA (THAM CHIẾU) ===\n{data_context[:2600]}\n\n"
        f"=== TRI THỨC MỞ RỘNG NGOÀI DATA ===\n{ext_block}\n\n"
        "=== KẾT QUẢ SO SÁNH & CÂU TRẢ LỜI TỐT NHẤT ==="
    )
    raw = _chat(provider, SYSTEM_COMPARE_ARBITER, user_prompt, llm).strip()
    if not raw:
        return data_answer, "project_corpus", "empty_arbiter_output"

    winner_code = "HYBRID"
    reason = "Đã so sánh câu trả lời trong data và tri thức mở rộng để chọn bản đầy đủ hơn."
    body = raw

    if "---" in raw:
        hdr_part, body_part = raw.split("---", 1)
        if body_part.strip():
            body = body_part.strip()
            for ln in hdr_part.splitlines():
                ln_s = ln.strip()
                if ln_s.upper().startswith("WINNER:"):
                    w_val = ln_s.split(":", 1)[1].strip().upper()
                    if "DATA" in w_val:
                        winner_code = "DATA"
                    elif "EXTERNAL" in w_val:
                        winner_code = "EXTERNAL"
                    else:
                        winner_code = "HYBRID"
                elif ln_s.upper().startswith("REASON:"):
                    r_val = ln_s.split(":", 1)[1].strip()
                    if r_val:
                        reason = r_val

    if winner_code == "DATA":
        return (body or data_answer), "project_corpus", reason

    tag = "[Đã đối chiếu Data nội bộ & Tri thức mở rộng Gemini — Chọn phương án đầy đủ hơn]"
    if tag not in body[:140] and "Ngoài dữ liệu" not in body[:140]:
        body = f"{tag}\n\n{body}"
    mapped_winner = "external_preferred" if winner_code == "EXTERNAL" else "hybrid_data_and_external"
    return body, mapped_winner, reason
