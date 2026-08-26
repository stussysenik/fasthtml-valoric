"""
StoryFrames × Cerebras — AI-assisted scene generation.

Uses the Cerebras inference API (OpenAI-compatible) to generate scene content:
algorithm selection, palette choice, and block copy — all from a text prompt.

The core layout engine stays pure — Cerebras only suggests parameters.
Deterministic rendering still happens locally via `engine.layout()`.

---
API surface:
    generate_scene(prompt: str) -> SceneDict
    suggest_algorithm(prompt: str) -> str
    suggest_palette(prompt: str) -> str
---

Environment:
    CEREBRAS_API_KEY  — required for AI features
    CEREBRAS_MODEL    — optional, defaults to "llama3.1-8b"
"""

import os
import json
import random
import urllib.request
import urllib.error

from .engine import make_scene, make_block, ALGORITHMS, PALETTES
from .intent import validate
from . import memory

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
API_KEY = os.environ.get("CEREBRAS_API_KEY", "")
MODEL = os.environ.get("CEREBRAS_MODEL", "llama3.1-8b")
BASE_URL = "https://api.cerebras.ai/v1/chat/completions"

# ---------------------------------------------------------------------------
# HTTP client — no external deps, just urllib
# ---------------------------------------------------------------------------
def _call_cerebras(messages: list[dict], temperature: float = 0.7):
    """Send a chat completion request to Cerebras. Returns content string or None."""
    if not API_KEY:
        return None

    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": 512,
    }).encode()

    req = urllib.request.Request(
        BASE_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            return data["choices"][0]["message"]["content"]
    except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError):
        return None

# ---------------------------------------------------------------------------
# AI generation functions
# ---------------------------------------------------------------------------
def is_available() -> bool:
    """Check if Cerebras API is configured."""
    return bool(API_KEY)


# ---------------------------------------------------------------------------
# Extraction — prompt → SceneIntent → scene, with one repair round
# ---------------------------------------------------------------------------
EXTRACTION_SCHEMA = {
    "algorithm": 'one of ["golden", "grid", "radial"] (required)',
    "palette": 'one of ["carbon", "ocean", "moss", "sunset", "violet", "amber", "mono"] (required)',
    "seed": "integer 100..9999 (required)",
    "caption": f"a short caption, max 80 chars",
    "blocks": '[1..6] of {"type": one of ["heading","body","label","stat","quote","small"], "text": str}',
}


def _parse_json(content: str):
    """Parse model output, tolerating markdown fences."""
    clean = content.strip()
    if clean.startswith("```"):
        clean = clean.split("\n", 1)[1]
        clean = clean.rsplit("\n```", 1)[0]
    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        return None


def _extract(prompt: str, transport) -> tuple:
    """Run the extraction loop. Returns (scene, source); never raises.

    source ∈ {model, repaired, fallback}. Every model reply passes
    validate() before the engine sees it.
    """
    system = (
        "You are a generative layout designer for StoryFrames. "
        "Given a scene description, output ONLY valid JSON matching this schema:\n"
        + "\n".join(f'  "{k}": {v}' for k, v in EXTRACTION_SCHEMA.items())
    )
    neighbors = memory.context_for(prompt)
    if neighbors:
        system += "\n\nSimilar past scenes:\n" + "\n".join(neighbors)
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]

    for attempt in ("model", "repaired"):
        content = transport(messages)
        if not content:
            break
        parsed = _parse_json(content)
        if parsed is None:
            messages = messages[:2] + [{"role": "assistant", "content": content},
                {"role": "user", "content": "That was not valid JSON. Output only JSON."}]
            continue
        violations = validate(parsed)
        if isinstance(violations, dict):
            intent = violations
            return _scene_from_intent(intent), attempt
        messages = messages[:2] + [{"role": "assistant", "content": content},
            {"role": "user", "content": "Fix these violations and output only corrected JSON: "
                                        + "; ".join(violations)}]

    return _fallback_scene(prompt), "fallback"


def _scene_from_intent(intent: dict) -> dict:
    """Intent → engine scene. Deterministic given intent."""
    return make_scene(
        algorithm=intent["algorithm"],
        seed=intent["seed"],
        pal=intent["palette"],
        caption=intent.get("caption", ""),
        blocks=[make_block(b["type"], b["text"]) for b in intent.get("blocks", [])]
               or [make_block("label", f"seed · {intent['algorithm']}")],
    )


def _fallback_scene(prompt: str) -> dict:
    """Deterministic keyword scene — same prompt in, same scene out."""
    rnd = random.Random(hash(prompt) % 2**32)
    algorithm = suggest_algorithm(prompt) if any(
        w in prompt.lower() for w in ("orbit", "grid", "order", "calm", "bold")
    ) else rnd.choice(ALGORITHMS)
    return make_scene(
        algorithm=algorithm,
        seed=rnd.randint(100, 9999),
        pal=suggest_palette(prompt),
        caption=prompt[:60],
        blocks=[
            make_block("heading", prompt.split(".")[0][:40]),
            make_block("body", "Generated from your prompt."),
            make_block("small", "AI-assisted"),
            make_block("label", "generated"),
        ],
    )


def generate_scene(prompt: str) -> tuple:
    """
    Generate a complete scene from a natural language prompt.

    Returns (scene_dict, source) where source ∈ {model, repaired, fallback}.
    The scene always passes validation; the API is never load-bearing.
    """
    return _extract(prompt, _transport)


def _transport(messages: list[dict]):
    return _call_cerebras(messages, temperature=0)


def suggest_algorithm(prompt: str) -> str:
    """Suggest an algorithm based on prompt mood. Returns algorithm name."""
    prompt_lower = prompt.lower()
    if any(w in prompt_lower for w in ["orbit", "center", "gravity", "radial", "spin", "around"]):
        return "radial"
    if any(w in prompt_lower for w in ["order", "grid", "structure", "columns", "rows", "matrix"]):
        return "grid"
    return "golden"


def suggest_palette(prompt: str) -> str:
    """Suggest a palette based on prompt mood. Returns palette name."""
    prompt_lower = prompt.lower()
    mood_map = {
        "ocean": ["sea", "water", "blue", "calm", "deep", "wave", "ocean"],
        "moss": ["forest", "green", "nature", "tree", "grow", "earth", "moss"],
        "sunset": ["sunset", "red", "warm", "dusk", "pink", "glow", "evening"],
        "violet": ["dream", "violet", "purple", "night", "mystic", "space", "cosmic"],
        "amber": ["gold", "amber", "light", "bright", "sun", "warm", "honey"],
        "mono": ["minimal", "mono", "clean", "simple", "white", "black", "contrast"],
        "carbon": ["dark", "carbon", "bold", "strong", "fire", "orange", "power"],
    }
    for palette, keywords in mood_map.items():
        if any(w in prompt_lower for w in keywords):
            return palette
    return "carbon"
