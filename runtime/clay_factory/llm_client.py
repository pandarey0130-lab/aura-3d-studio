"""Zero-Dependency Multimodal LLM / VLM Client for the 6-Agent World-Model OS.

Supports:
  - Google Gemini REST API (default: gemini-3-flash-preview / gemini-3.1-pro-preview)
    with native text + base64 JPEG multimodal vision + structured JSON mode.
  - Automatic key fallback (GEMINI_API_KEY -> GEMINI_API_KEY_2).
  - Runtime model & custom API key overrides from the Visual OS Settings Drawer.
"""
import base64
import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from .net_utils import open_url

RUNTIME_AI_CONFIG: Dict[str, Any] = {
    "provider": "gemini",
    "model": os.environ.get("CLAY_FACTORY_MODEL", "gemini-3-flash-preview"),
    "vision_model": os.environ.get("CLAY_FACTORY_VISION_MODEL", "gemini-3-flash-preview"),
    "api_key_override": "",
    "temperature": 0.35,
}


def get_api_keys() -> List[str]:
    keys = []
    if RUNTIME_AI_CONFIG.get("api_key_override"):
        keys.append(RUNTIME_AI_CONFIG["api_key_override"].strip())
    for env_k in ("GEMINI_API_KEY", "GEMINI_API_KEY_2", "GOOGLE_API_KEY"):
        val = os.environ.get(env_k, "").strip()
        if val and val not in keys:
            keys.append(val)
    return keys


def get_ai_status() -> Dict[str, Any]:
    keys = get_api_keys()
    return {
        "connected": len(keys) > 0,
        "key_count": len(keys),
        "provider": RUNTIME_AI_CONFIG["provider"],
        "model": RUNTIME_AI_CONFIG["model"],
        "vision_model": RUNTIME_AI_CONFIG["vision_model"],
        "available_models": [
            "gemini-3-flash-preview",
            "gemini-3.1-pro-preview",
            "gemini-3.1-flash-lite-preview",
            "gemini-2.5-pro",
        ],
    }


def _extract_json(text: str) -> Any:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
        if m:
            return json.loads(m.group(1))
        raise


def call_gemini(
    prompt: str,
    system_instruction: str = "",
    image_paths: Optional[List[str]] = None,
    expect_json: bool = False,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    timeout: int = 90,
) -> Any:
    keys = get_api_keys()
    if not keys:
        raise RuntimeError("未检测到 GEMINI_API_KEY，请在右上角「AI 模型设置」中配置密钥。")

    mdl = model or (RUNTIME_AI_CONFIG["vision_model"] if image_paths else RUNTIME_AI_CONFIG["model"])
    temp = RUNTIME_AI_CONFIG["temperature"] if temperature is None else temperature

    parts: List[Dict[str, Any]] = []
    if image_paths:
        for ip in image_paths:
            if os.path.isfile(ip):
                with open(ip, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                mime = "image/png" if ip.lower().endswith(".png") else "image/jpeg"
                parts.append({"inline_data": {"mime_type": mime, "data": b64}})
    parts.append({"text": prompt})

    body: Dict[str, Any] = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": temp},
    }
    if expect_json:
        body["generationConfig"]["responseMimeType"] = "application/json"
    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    last_err = None
    fallback_models = []
    for cand_m in [mdl, "gemini-3.1-flash-lite-preview", "gemini-2.5-flash-lite", "gemini-3-flash-preview", "gemini-3.1-pro-preview"]:
        if cand_m and cand_m not in fallback_models:
            fallback_models.append(cand_m)

    for try_model in fallback_models:
        for key in keys:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{try_model}:generateContent?key={key}"
            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            try:
                with open_url(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                cand = data["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in cand).strip()
                return _extract_json(text) if expect_json else text
            except urllib.error.HTTPError as e:
                err_body = ""
                try:
                    err_body = e.read().decode("utf-8", errors="ignore")[:300]
                except Exception:
                    pass
                last_err = RuntimeError(f"Gemini HTTP {e.code} ({try_model}): {err_body}")
                if e.code in (404, 429, 500, 502, 503, 504):
                    continue
                raise last_err
            except Exception as e:
                last_err = e
                continue

    raise last_err or RuntimeError("Gemini API call failed.")
