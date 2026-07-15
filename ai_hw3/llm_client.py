from __future__ import annotations

import os

from dotenv import load_dotenv
from litellm import completion

load_dotenv()


def _first_env(*names: str) -> str | None:
    for name in names:
        value = os.getenv(name)
        if value:
            return value.strip()
    return None


def _ensure_llm_env() -> None:
    api_key = _first_env("LITELLM_API_KEY", "OPENAI_API_KEY")
    base_url = _first_env("LITELLM_BASE_URL", "OPENAI_BASE_URL")

    missing: list[str] = []
    if not api_key:
        missing.append("LITELLM_API_KEY")
    if not base_url:
        missing.append("LITELLM_BASE_URL")

    if missing:
        raise RuntimeError(
            "Missing required LLM settings: "
            + ", ".join(missing)
            + ". Please copy .env.example to .env and fill in the LiteLLM gateway values."
        )

    os.environ.setdefault("OPENAI_API_KEY", api_key)
    os.environ.setdefault("OPENAI_API_BASE", base_url.rstrip("/"))


def chat_completion(
    *,
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.2,
    max_tokens: int = 1600,
    reasoning_effort: str | None = None,
) -> str:
    _ensure_llm_env()

    api_key = _first_env("LITELLM_API_KEY", "OPENAI_API_KEY")
    base_url = _first_env("LITELLM_BASE_URL", "OPENAI_BASE_URL")

    # Prefix with "openai/" so LiteLLM routes through the OpenAI-compatible
    # gateway instead of trying provider-specific SDKs (e.g. Vertex AI).
    routed_model = model if "/" in model else f"openai/{model}"

    request_kwargs = dict(
        model=routed_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=api_key,
        api_base=base_url.rstrip("/"),
    )
    if reasoning_effort:
        request_kwargs["reasoning_effort"] = reasoning_effort
        request_kwargs["allowed_openai_params"] = ["reasoning_effort"]

    response = completion(**request_kwargs)

    content = response.choices[0].message.content
    if content is None:
        return ""
    return content.strip()
