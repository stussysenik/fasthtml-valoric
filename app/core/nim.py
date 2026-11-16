"""
StoryFrames × NVIDIA NIM — AI-assisted scene generation.

Uses the NVIDIA NIM inference API (OpenAI-compatible, integrate.api.nvidia.com)
to extract scene parameters from a text prompt. The core layout engine stays
pure — the model only proposes parameters; `intent.validate()` disposes.

Model identity is configuration: set NIM_MODEL to swap
(e.g. mistralai/mistral-nemotron, google/gemma-3-12b-it) without code changes.

---
API surface:
    is_available() -> bool
    generate_scene(prompt: str) -> (scene dict, source ∈ {model, repaired, fallback})
---

Environment:
    NVIDIA_API_CREDENTIALS  — API key (falls back to NIM_API_KEY / NVIDIA_API_KEY)
    NIM_MODEL               — optional; defaults to the omni-modal Nemotron 3 Nano
"""

import os
import json
import random
import urllib.request
import urllib.error

from .engine import make_scene, make_block, ALGORITHMS
from .intent import validate
from . import memory

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
MODEL = os.environ.get("NIM_MODEL", "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning")
BASE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"


def _api_key():
    """Credential at call time — env may load after import."""
    return (os.environ.get("NVIDIA_API_CREDENTIALS")
            or os.environ.get("NIM_API_KEY")
            or "")

# ---------------------------------------------------------------------------
# HTTP client — no external deps, just urllib
# ---------------------------------------------------------------------------
def _call_nim(messages: list[dict], temperature: float = 0):
    """Send a chat completion request to NIM. Returns content string or None."""
    key = _api_key()
    if not key:
        return None

    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": 1024,  # reasoning models spend tokens on CoT before JSON
    }).encode()

    req = urllib.request.Request(
        BASE_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            return data["choices"][0]["message"]["content"]
    except (OSError, urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError):
        # OSError spans socket/SSL/read-timeouts — transport death is never
        # fatal: the caller falls back to deterministic generation.
        return None

# ---------------------------------------------------------------------------
# Extraction — prompt → SceneIntent → scene, with one repair round
# ---------------------------------------------------------------------------
EXTRACTION_SCHEMA = {
    "algorithm": 'one of ["golden", "grid", "radial", "spiral", "mosaic", "stack"] (required)',
    "palette": 'one of ["carbon", "ocean", "moss", "sunset", "violet", "amber", "mono"] (required)',
    "seed": "integer 100..9999 (required)",
    "caption": f"a short caption, max 80 chars",
    "blocks": '[1..6] of {"type": one of ["heading","body","label","stat","quote","small"], "text": str}',
}


def _parse_json(content: str):
    """Parse model output, tolerating fences and prose around the object."""
    clean = content.strip()
    if clean.startswith("```"):
        clean = clean.split("\n", 1)[1]
        clean = clean.rsplit("\n```", 1)[0]
    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        pass
    start, end = clean.find("{"), clean.rfind("}")
    if 0 <= start < end:
        try:
            return json.loads(clean[start:end + 1])
        except json.JSONDecodeError:
            return None
    return None


def is_available() -> bool:
    """Check if NIM API is configured."""
    return bool(_api_key())


def generate_scene(prompt: str) -> tuple:
    """
    Generate a complete scene from a natural language prompt.

    Returns (scene_dict, source) where source ∈ {model, repaired, fallback}.
    The scene always passes validation; the API is never load-bearing.
    """
    return _extract(prompt, _transport)


def _transport(messages: list[dict]):
    return _call_nim(messages, temperature=0)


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
    base = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]

    for attempt in ("model", "repaired"):
        content = transport(base)
        if not content:
            break
        parsed = _parse_json(content)
        if parsed is None:
            base = base + [{"role": "assistant", "content": content},
                {"role": "user", "content": "That was not valid JSON. Output only JSON."}]
            continue
        violations = validate(parsed)
        if isinstance(violations, dict):
            return _scene_from_intent(violations), attempt
        base = base + [{"role": "assistant", "content": content},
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


def suggest_algorithm(prompt: str) -> str:
    """Suggest an algorithm based on prompt mood."""
    p = prompt.lower()
    if any(w in p for w in ["orbit", "center", "gravity", "radial", "spin", "around"]):
        return "radial"
    if any(w in p for w in ["order", "grid", "structure", "columns", "rows", "matrix"]):
        return "grid"
    if any(w in p for w in ["spiral", "swirl", "vortex", "curve", "flow", "cascade"]):
        return "spiral"
    if any(w in p for w in ["mosaic", "tile", "patchwork", "collage", "fragment", "stained"]):
        return "mosaic"
    if any(w in p for w in ["stack", "layer", "band", "strip", "magazine", "editorial"]):
        return "stack"
    return "golden"


def suggest_palette(prompt: str) -> str:
    """Suggest a palette based on prompt mood."""
    mood_map = {
        "ocean": ["sea", "water", "blue", "calm", "deep", "wave", "ocean"],
        "moss": ["forest", "green", "nature", "tree", "grow", "earth", "moss"],
        "sunset": ["sunset", "red", "warm", "dusk", "pink", "glow", "evening"],
        "violet": ["dream", "violet", "purple", "night", "mystic", "space", "cosmic"],
        "amber": ["gold", "amber", "light", "bright", "sun", "honey"],
        "mono": ["minimal", "mono", "clean", "simple", "white", "black", "contrast"],
        "carbon": ["dark", "carbon", "bold", "strong", "fire", "orange", "power"],
    }
    for name, words in mood_map.items():
        if any(w in prompt.lower() for w in words):
            return name
    return "carbon"
