from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

try:
    from json_repair import repair_json
except Exception:  # pragma: no cover
    repair_json = None

from openai import OpenAI


@dataclass
class LLMConfig:
    name: str
    model: str
    api_key: str
    base_url: str | None = None
    max_retries: int = 3

    @classmethod
    def from_env(cls, prefix: str, default_model: str) -> "LLMConfig":
        return cls(
            name=prefix.lower(),
            model=os.environ.get(f"{prefix}_MODEL", default_model),
            api_key=os.environ.get(f"{prefix}_API_KEY", ""),
            base_url=os.environ.get(f"{prefix}_BASE_URL") or None,
        )

    @property
    def enabled(self) -> bool:
        return bool(self.api_key and self.model)


def default_llm_configs() -> tuple[LLMConfig, LLMConfig, LLMConfig]:
    return (
        LLMConfig.from_env("LLM1", "deepseek-v4-flash"),
        LLMConfig.from_env("LLM2", "claude-opus-4-7"),
        LLMConfig.from_env("JUDGE", "gpt-5.4"),
    )


def parse_json_text(text: str) -> Any:
    import json
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        stripped = stripped.replace("json\n", "", 1).strip()
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        if repair_json is None:
            raise
        return json.loads(repair_json(stripped))


def chat_json(cfg: LLMConfig, system: str, user: str) -> Any:
    if not cfg.enabled:
        raise RuntimeError(f"{cfg.name} is not configured. Set {cfg.name.upper()}_API_KEY and model env vars.")
    client = OpenAI(api_key=cfg.api_key, base_url=cfg.base_url)
    last_exc: Exception | None = None
    for attempt in range(cfg.max_retries):
        try:
            resp = client.chat.completions.create(
                model=cfg.model,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                temperature=0,
            )
            content = resp.choices[0].message.content or ""
            return parse_json_text(content)
        except Exception as exc:  # pragma: no cover - depends on network/API
            last_exc = exc
            time.sleep(min(2 + attempt * 3, 15))
    raise RuntimeError(f"LLM call failed after {cfg.max_retries} attempts: {last_exc}")

