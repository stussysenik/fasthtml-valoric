"""
SceneIntent — the closed contract between language and layout (L2).

Extraction proposes; validation disposes. Nothing from a model reaches the
engine until it passes `validate()`: every field checked against closed sets,
unknown keys named and refused. No coercion, no defaults for required fields.

Pure module — no network, no I/O.
"""

from .engine import ALGORITHMS

PALETTE_NAMES = ["carbon", "ocean", "moss", "sunset", "violet", "amber", "mono"]
BLOCK_TYPES = ["heading", "body", "label", "stat", "quote", "small"]
SEED_MIN, SEED_MAX = 100, 9999
MAX_BLOCKS = 6
MAX_CAPTION = 80


def validate(raw):
    """Validate an extraction candidate against SceneIntent.

    Returns the cleaned intent dict when valid, else a list of violation
    strings — one per defect, each naming its field.
    """
    if not isinstance(raw, dict):
        return ["intent: expected object"]

    v = []
    v += _check_enum(raw.get("algorithm"), "algorithm", ALGORITHMS, required=True)
    v += _check_enum(raw.get("palette"), "palette", PALETTE_NAMES, required=True)
    seed = raw.get("seed")
    if isinstance(seed, bool) or not isinstance(seed, int):
        v.append(f"seed: {seed!r} is not an integer")
    elif not (SEED_MIN <= seed <= SEED_MAX):
        v.append(f"seed: {seed} outside {SEED_MIN}..{SEED_MAX}")
    v += _check_caption(raw.get("caption"))
    v += _check_blocks(raw.get("blocks"))

    unknown = set(raw) - {"algorithm", "palette", "seed", "caption", "blocks"}
    v += [f"{key}: unknown key" for key in sorted(unknown)]

    return v or {k: raw[k] for k in ("algorithm", "palette", "seed", "caption", "blocks")}


def _check_enum(value, field, allowed, required):
    if value is None:
        return [f"{field}: missing"] if required else []
    if not isinstance(value, str) or value not in allowed:
        return [f"{field}: {value!r} not in {allowed}"]
    return []


def _check_caption(caption):
    if caption is None:
        return []
    if not isinstance(caption, str):
        return ["caption: not a string"]
    if len(caption) > MAX_CAPTION:
        return [f"caption: {len(caption)} chars exceeds {MAX_CAPTION}"]
    return []


def _check_blocks(blocks):
    if blocks is None:
        return ["blocks: missing"]
    if not isinstance(blocks, list):
        return ["blocks: not a list"]
    if not (1 <= len(blocks) <= MAX_BLOCKS):
        return [f"blocks: {len(blocks)} outside 1..{MAX_BLOCKS}"]
    out = []
    for i, b in enumerate(blocks):
        btype = b.get("type") if isinstance(b, dict) else None
        if btype not in BLOCK_TYPES:
            out.append(f"blocks[{i}]: type {btype!r} not in {BLOCK_TYPES}")
        text = b.get("text") if isinstance(b, dict) else None
        if not isinstance(text, str) or not text.strip():
            out.append(f"blocks[{i}]: empty text")
    return out
