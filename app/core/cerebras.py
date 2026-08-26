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
import urllib.request
import urllib.error
from typing import Optional

from .engine import make_scene, make_block, ALGORITHMS, PALETTES

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
API_KEY = os.environ.get("CEREBRAS_API_KEY", "")
MODEL = os.environ.get("CEREBRAS_MODEL", "llama3.1-8b")
BASE_URL = "https://api.cerebras.ai/v1/chat/completions"

# ---------------------------------------------------------------------------
# HTTP client — no external deps, just urllib
# ---------------------------------------------------------------------------
def _call_cerebras(messages: list[dict], temperature: float = 0.7) -> Optional[str]:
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


def generate_scene(prompt: str) -> dict:
    """
    Generate a complete scene from a natural language prompt.

    Returns a scene dict compatible with engine.make_scene():
        {algorithm, seed, palette, caption, blocks}

    Falls back to a deterministic random scene if API is unavailable.
    """
    system = (
        "You are a generative layout designer for StoryFrames. "
        "Given a scene description, output JSON with these fields:\n"
        '  "algorithm": one of ["golden", "grid", "radial"]\n'
        '  "palette": one of ["carbon", "ocean", "moss", "sunset", "violet", "amber", "mono"]\n'
        '  "caption": a short poetic caption (max 12 words)\n'
        '  "heading": main heading text (max 6 words)\n'
        '  "body": supporting body text (max 20 words)\n'
        '  "small": a small label or tag (max 4 words)\n'
        "Output ONLY valid JSON, no markdown, no commentary."
    )

    content = _call_cerebras([
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ])

    if content:
        try:
            # Strip markdown fences if present
            clean = content.strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1]  # remove ```json line
                clean = clean.rsplit("\n```", 1)[0]  # remove closing ```
            parsed = json.loads(clean)
            return make_scene(
                algorithm=parsed.get("algorithm", "golden"),
                seed=__import__("random").randint(100, 9999),
                pal=parsed.get("palette", "carbon"),
                caption=parsed.get("caption", ""),
                blocks=[
                    make_block("heading", parsed.get("heading", "Untitled")),
                    make_block("body", parsed.get("body", "")),
                    make_block("small", parsed.get("small", "")),
                    make_block("label", f"seed · {parsed.get('algorithm', 'golden')}"),
                ],
            )
        except (json.JSONDecodeError, KeyError):
            pass

    # Fallback: deterministic random scene
    import random
    rnd = random.Random(hash(prompt) % 2**32)
    return make_scene(
        algorithm=rnd.choice(ALGORITHMS),
        seed=rnd.randint(100, 9999),
        pal=rnd.choice([p[0] for p in PALETTES]),
        caption=prompt[:60],
        blocks=[
            make_block("heading", prompt.split(".")[0][:40]),
            make_block("body", "Generated from your prompt."),
            make_block("small", "AI-assisted"),
            make_block("label", "generated"),
        ],
    )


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
