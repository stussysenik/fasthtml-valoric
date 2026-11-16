"""
StoryFrames Core — the microkernel.

This is the irreducible product: a generative layout engine that turns
(seed, algorithm, blocks, palette) into positioned, renderable scenes.
No auth, no DB, no HTTP — just pure functions and data.
"""

import math, random

# ---------------------------------------------------------------------------
# Canvas + design tokens
# ---------------------------------------------------------------------------
W, H = 960, 540  # 16:9 generative canvas

PALETTES = [
    ("carbon", "#FF5A1F", "#0E0F12", "#F4F1EA"),
    ("ocean",  "#4D8AFF", "#06122B", "#EAF2FF"),
    ("moss",   "#3FAE5A", "#0C1A10", "#EAF6EC"),
    ("sunset", "#E8436A", "#1A0A14", "#FDECEF"),
    ("violet", "#A78BFA", "#100A24", "#F1ECFE"),
    ("amber",  "#E6A200", "#1A1200", "#FBF3DC"),
    ("mono",   "#999999", "#101010", "#F2F2F2"),
]

ALGORITHMS = ["golden", "grid", "radial", "spiral", "mosaic", "stack"]

# ---------------------------------------------------------------------------
# Generative layout engine — pure functions of (seed, algorithm, blocks)
# ---------------------------------------------------------------------------
def _rng(seed): return random.Random(seed)

def _golden_split(r, depth, cells, rnd):
    phi = 1.6180339887
    if depth <= 0 or r[2] < 170 or r[3] < 170:
        cells.append(r); return
    if r[2] >= r[3]:
        w1 = round(r[2] / phi)
        _golden_split((r[0], r[1], w1, r[3]), depth - 1, cells, rnd)
        _golden_split((r[0] + w1, r[1], r[2] - w1, r[3]), depth - 1, cells, rnd)
    else:
        h1 = round(r[3] / phi)
        _golden_split((r[0], r[1], r[2], h1), depth - 1, cells, rnd)
        _golden_split((r[0], r[1] + h1, r[2], r[3] - h1), depth - 1, cells, rnd)

def _grid(r, depth, cells, rnd):
    cols, rows = rnd.choice([2, 3, 4]), rnd.choice([2, 3])
    cw, ch = r[2] / cols, r[3] / rows
    order = [(c, rr) for rr in range(rows) for c in range(cols)]
    rnd.shuffle(order)
    for c, rr in order:
        cells.append((round(r[0] + c * cw), round(r[1] + rr * ch), round(cw), round(ch)))

def _radial(r, depth, cells, rnd):
    cx, cy = r[0] + r[2] / 2, r[1] + r[3] / 2
    n = rnd.randint(4, 7)
    for i in range(n):
        ang = (2 * math.pi * i) / n + rnd.uniform(-0.25, 0.25)
        rad = min(r[2], r[3]) * rnd.uniform(0.16, 0.30)
        cells.append((round(cx + math.cos(ang) * rad * 1.7 - rad / 2),
                      round(cy + math.sin(ang) * rad * 1.3 - rad / 2),
                      round(rad), round(rad)))
    cells.append((round(cx - 150), round(cy - 90), 300, 180))


def _spiral(r, depth, cells, rnd):
    """Fibonacci spiral — cells spiral inward, shrinking by phi.

    Organic, dynamic. Blocks orbit a shrinking center, each one smaller
    than the last. The eye follows the curve inward.
    """
    phi = 1.6180339887
    x, y, w, h = r
    n = rnd.randint(5, 8)
    for i in range(n):
        # Each cell shrinks by phi, rotates ~90°
        sw = round(w / (phi ** (i * 0.5)))
        sh = round(h / (phi ** (i * 0.5)))
        # Offset rotates around the center
        angle = i * math.pi / 2 + rnd.uniform(-0.2, 0.2)
        cx = x + w / 2 + math.cos(angle) * (w - sw) / 2 * 0.6
        cy = y + h / 2 + math.sin(angle) * (h - sh) / 2 * 0.6
        cells.append((round(cx - sw / 2), round(cy - sh / 2), sw, sh))


def _mosaic(r, depth, cells, rnd):
    """Irregular mosaic — varying-size tiles filling the canvas.

    No strict grid. Tiles of different sizes pack the space like
    a stained-glass window. Each tile is a different proportion.
    """
    x, y, w, h = r
    n = rnd.randint(5, 9)
    for i in range(n):
        # Random size between 18% and 45% of canvas
        tw = round(w * rnd.uniform(0.18, 0.45))
        th = round(h * rnd.uniform(0.18, 0.45))
        # Position within canvas bounds (clamped)
        tx = round(x + max(0, min(rnd.uniform(-10, w - tw + 10), w - tw)))
        ty = round(y + max(0, min(rnd.uniform(-10, h - th + 10), h - th)))
        cells.append((tx, ty, tw, th))


def _stack(r, depth, cells, rnd):
    """Stacked bands — horizontal layers, editorial rhythm.

    Clean horizontal bands of varying height. Each band is full-width.
    Feels like a magazine spread or vertical filmstrip.
    """
    x, y, w, h = r
    n = rnd.randint(3, 6)
    # Varying band heights that sum to canvas height
    weights = [rnd.uniform(0.8, 1.5) for _ in range(n)]
    total_w = sum(weights)
    band_h = round(h / total_w * weights[0])
    for i in range(n):
        if i == n - 1:
            bh = h - (y - r[1])  # last band takes remaining space
        else:
            bh = round(h * weights[i] / total_w)
        cells.append((x, round(y), w, bh))
        y += bh
        if y >= r[1] + h:
            break

def layout(algorithm, blocks, seed):
    """Generate positioned cells from an algorithm + blocks + seed.

    Returns list of {x, y, w, h, block} dicts.
    Pure function — no side effects, deterministic for a given seed.
    """
    rnd = _rng(seed)
    cells = []
    root = (0, 0, W, H)
    {"golden": _golden_split, "grid": _grid, "radial": _radial,
     "spiral": _spiral, "mosaic": _mosaic, "stack": _stack}[algorithm](root, 3, cells, rnd)
    if not blocks:
        return []
    return [{"x": x, "y": y, "w": w, "h": h, "block": blocks[i % len(blocks)]}
            for i, (x, y, w, h) in enumerate(cells)]

def palette(name):
    """Resolve palette dict from name. Falls back to 'carbon'."""
    for n, a, b, i in PALETTES:
        if n == name: return {"accent": a, "bg": b, "ink": i}
    return {"accent": "#FF5A1F", "bg": "#0E0F12", "ink": "#F4F1EA"}

# ---------------------------------------------------------------------------
# Data models — plain dicts, no ORM
# ---------------------------------------------------------------------------
def make_block(type="heading", text=""):
    return {"type": type, "text": text}

def make_scene(algorithm, seed, pal, caption="", blocks=None):
    return {
        "algorithm": algorithm,
        "seed": seed,
        "palette": pal,
        "caption": caption,
        "blocks": blocks or [],
    }

def make_story(id, title, author="anonymous", scenes=None):
    return {
        "id": id,
        "title": title,
        "author": author,
        "scenes": scenes or [],
    }

# ---------------------------------------------------------------------------
# Demo content
# ---------------------------------------------------------------------------
DEMO_ID = "demo"

def demo_stories():
    """Seed data for first-run experience."""
    return {
        "demo": make_story("demo", "Origin — a StoryFrames demo", "StoryFrames", [
            make_scene("golden", 101, "carbon", "I. Origin — a single idea, split by the golden ratio.", [
                make_block("heading", "Every story\nis a shape."),
                make_block("small", "A generative layout engine"),
                make_block("body", "We don't design pages. We grow them — from a seed, an algorithm, and a handful of blocks."),
                make_block("label", "seed 101 · golden"),
            ]),
            make_scene("grid", 202, "ocean", "II. Structure — the grid imposes order, then breaks it.", [
                make_block("small", "Grid"),
                make_block("heading", "Constraint\nis a\ncreative\nact."),
                make_block("body", "A grid is a promise. Break it on purpose."),
                make_block("stat", "37 :: layouts from one seed"),
                make_block("label", "seed 202 · grid"),
            ]),
            make_scene("radial", 303, "sunset", "III. Radial — ideas orbit a center of gravity.", [
                make_block("heading", "Pull\ntoward\ncenter."),
                make_block("quote", "The best compositions feel inevitable, not arranged.::"),
                make_block("small", "Radial field"),
                make_block("body", "Scatter, then anchor. The eye needs somewhere to land."),
                make_block("label", "seed 303 · radial"),
            ]),
            make_scene("golden", 404, "violet", "IV. Return — the spiral closes where it began.", [
                make_block("heading", "The end\nis the\nbeginning."),
                make_block("body", "Save your story. Share the link. The seed reproduces the whole thing — no assets, no database. Just math."),
                make_block("stat", "∞ :: reproducible"),
                make_block("label", "seed 404 · golden"),
            ]),
        ]),
    }
