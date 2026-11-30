"""Optional LLM backend (Claude via the official Anthropic SDK).

GROUNDTRUTH runs fully offline with deterministic rules. With `--llm`, agents
that read unstructured text (meeting transcripts) use Claude for extraction
instead of heuristics. The model is configurable; in client deployments this
module is pointed at the client's own tenant (Bedrock, Vertex, Foundry).
"""

from __future__ import annotations

import json
import os

MODEL = os.environ.get("GROUNDTRUTH_MODEL", "claude-opus-5-5")


class LLMUnavailable(RuntimeError):
    pass


def structured(system: str, prompt: str, schema: dict) -> dict:
    """One call, JSON out, validated against `schema` by the API."""
    try:
        import anthropic
    except ImportError as exc:  # pragma: no cover
        raise LLMUnavailable("pip install 'groundtruth[llm]' to use --llm") from exc

    client = anthropic.Anthropic()
    try:
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}},
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.AuthenticationError as exc:
        raise LLMUnavailable("No Anthropic credentials found (set ANTHROPIC_API_KEY).") from exc
    except anthropic.APIConnectionError as exc:
        raise LLMUnavailable(f"Cannot reach the Anthropic API: {exc}") from exc

    if response.stop_reason == "refusal":
        raise LLMUnavailable("The model declined this request.")
    if response.stop_reason == "max_tokens":
        raise LLMUnavailable("The model response was truncated.")
    text = "".join(b.text for b in response.content if b.type == "text")
    return json.loads(text)
