# Build: StoryFrames

> **What are we building?** A generative layout engine disguised as a storytelling tool.
> You give it a seed, an algorithm, and some words. It grows a layout. No templates. No drag-and-drop. Just math.

---

## Table of Contents

1. [What StoryFrames Is](#what-storyframes-is)
2. [The Architecture (Microkernel)](#the-architecture-microkernel)
3. [The Two Contexts: Landing vs Product](#the-two-contexts-landing-vs-product)
4. [The Theme System](#the-theme-system)
5. [The Generative Engine](#the-generative-engine)
6. [NVIDIA NIM Integration](#nvidia-nim-integration)
7. [Running Locally](#running-locally)
8. [Deploying](#deploying)
9. [Testing](#testing)
10. [Where to Go Next](#where-to-go-next)

---

## What StoryFrames Is

StoryFrames is a web app where **stories are made of scenes**, and **scenes are grown, not designed**.

Each scene is a deterministic layout generated from three inputs:
- A **seed** (a number — the DNA)
- An **algorithm** (golden ratio, grid, or radial)
- **Blocks** (headings, body text, labels, stats, quotes)

Change the seed → the layout mutates. Change the algorithm → the personality shifts. Same seed + same algorithm = same layout, every time, on any device. No assets. No images. No fonts to load. The browser renders everything with CSS.

### The key insight

The core is a **pure function**: `(seed, algorithm, blocks) → positioned cells`. No HTTP. No database. No side effects. Everything else — auth, persistence, billing, the web layer — is a plugin that wraps this core.

---

## The Architecture (Microkernel)

```
app/
├── core/              ← THE MICROKERNEL (pure, no dependencies)
│   ├── engine.py        · layout(), palette(), make_scene(), make_block()
│   ├── renderer.py      · render_scene(), render_thumbnail()
│   └── nim.py           · AI-assisted scene extraction (optional, NVIDIA NIM)
│
├── plugins/           ← FEATURE EXTENSIONS (independent, swappable)
│   ├── db.py            · SQLite persistence
│   ├── auth.py          · Session-based auth (PBKDF2, no deps)
│   └── billing.py       · Free/Pro tier enforcement
│
├── routes/            ← THIN HTTP LAYER (wires core + plugins to HTTP)
│   └── __init__.py      · Two contexts: landing_page() + product_page()
│
├── ui/                ← DESIGN SYSTEM
│   └── __init__.py      · Scandinavian design, light/dark themes
│
└── __init__.py        ← APP FACTORY + route registration
```

### Why this shape?

The **core** is testable in isolation — no server, no database, no mocking. You call `layout("golden", blocks, 42)` and get back positioned cells. That's it.

**Plugins** are independent. You can remove billing and the app still works. You can swap SQLite for Postgres and the core doesn't care.

**Routes** are thin. They parse HTTP, call core functions, wrap the result in HTML. No business logic lives here.

**UI** is a design system, not inline styles. One CSS file, two themes, zero frameworks.

---

## The Two Contexts: Landing vs Product

StoryFrames has **two distinct interfaces** that share a design language but serve different purposes:

### Landing Page (`landing_page()`)

**Purpose:** Sell the idea. Make you feel something.

**Characteristics:**
- Editorial layout — big type, generous whitespace
- One idea per section
- Marketing copy, demo thumbnails, feature grid
- Minimal navigation — logo, login, theme toggle
- Feels like a magazine spread

**Sections:**
1. Hero — one sentence, big type, CTA
2. Demo — live scene thumbnails from the demo story
3. How it works — 3-step explainer
4. Features — what makes it different
5. CTA — final push to sign up
6. Footer — minimal links

### Product Page (`product_page()`)

**Purpose:** Be a tool. Help you get work done.

**Characteristics:**
- Sticky top bar with nav
- Information-dense but readable
- Forms, filmstrips, scene editor
- Functional, not decorative
- Feels like a well-made dashboard

**Used for:** Dashboard, story player, editor, login, register, pricing

### The separation

```python
# Public — marketing
def home_route(session):
    return landing_page(stories)     # ← editorial, big type

# Private — tool
def dashboard_route(session):
    return product_page("Dashboard", nav, content)  # ← functional, dense
```

Both use the same design tokens (colors, typography, spacing) but compose them differently. The landing page uses `t-display` (clamp(2.8rem, 7vw, 5rem)) for headlines. The product page uses `t-headline` (clamp(1.8rem, 4vw, 2.8rem)). Same system, different scale.

---

## The Theme System

Two themes, one CSS file, zero JavaScript frameworks.

### How it works

A `data-theme` attribute on `<html>` controls everything:

```html
<html data-theme="light">  <!-- warm paper, dark ink -->
<html data-theme="dark">   <!-- deep slate, light ink -->
```

All colors are **CSS custom properties** — the variable names stay the same, only the values change:

```css
[data-theme="light"] {
    --bg:         #F5F3EF;      /* warm paper */
    --surface:    #FFFFFF;
    --text:       #1A1815;      /* near-black ink */
    --accent:     #FF5A1F;      /* coral */
}

[data-theme="dark"] {
    --bg:         #E0E0E0;      /* lighter for testing */
    --surface:    #FFFFFF;
    --text:       #1A1815;
    --accent:     #FF5A1F;
}
```

### The toggle

```html
<button onclick="toggleTheme()" class="theme-toggle">
    <span class="theme-icon-light">☀</span>   <!-- shown in dark mode -->
    <span class="theme-icon-dark">☾</span>    <!-- shown in light mode -->
</button>
```

The JS is 15 lines. It reads/writes `localStorage` and swaps `data-theme`. No React, no state management, no re-render.

### Design principles (Scandinavian)

1. **Restraint** — nothing decorative without purpose
2. **White space is a material** — not an absence
3. **Typography does the heavy lifting** — one font family, 5 sizes
4. **Function determines form** — the layout serves the content
5. **Light and shadow define depth** — not borders or outlines

The accent color (`--accent: #FF5A1F`) is the ONE loud thing. Everything else is muted. This creates visual hierarchy without clutter.

---

## The Generative Engine

The core is three pure functions:

### `layout(algorithm, blocks, seed) → cells`

Takes an algorithm name, a list of content blocks, and a seed. Returns a list of positioned cells: `{x, y, w, h, block}`.

Three algorithms:

| Algorithm | Personality | Best for |
|-----------|-------------|----------|
| `golden`  | Recursive phi-ratio subdivision. Organic, editorial. | Headlines, long-form |
| `grid`    | Shuffled column/row fill. Structured but playful. | Data, comparisons |
| `radial`  | Blocks orbit a gravitational center. Dynamic, focused. | Quotes, single ideas |

### `palette(name) → {accent, bg, ink}`

Resolves a palette name to a color dict. Seven palettes: carbon, ocean, moss, sunset, violet, amber, mono.

### `render_scene(scene) → FastHTML`

Takes a scene dict, runs `layout()` and `palette()`, returns positioned HTML.

### Determinism

Same inputs → same output. Always. This means:
- Seeds are **shareable** — send someone a seed, they get your layout
- **No assets** — the layout is reproduced by running the function
- **No database for layouts** — just store the seed + algorithm + blocks

---

## NVIDIA NIM Integration

Optional AI-assisted scene extraction via the NVIDIA NIM API
(OpenAI-compatible, `integrate.api.nvidia.com`).

### How it works

1. User types a description: *"A calm ocean scene with waves"*
2. StoryFrames sends it to the configured NIM model with a closed JSON schema
3. The reply passes `intent.validate()`; violations trigger one repair round
4. Still invalid or unreachable → deterministic keyword fallback renders locally

The core engine stays pure — the model only proposes parameters. Model
identity is configuration: swap `NIM_MODEL` without touching code.

### Default model

`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` — omni-modal MoE (text,
image, video, audio), medium tier: 30B parameters, ~3B active. Verified
against the live API; typical extraction latency 9–14s with instant
deterministic fallback on failure. Model provisioning varies by account —
check `GET /v1/models` and set `NIM_MODEL` accordingly
(e.g. `mistralai/mistral-nemotron`).

### Setup

```bash
# .env.local
CEREBRAS_API_KEY=csk-your-key-here
NIM_MODEL=nvidia/nemotron-3-nano-omni-30b-a3b-reasoning   # optional
```

### API surface

```python
from app.core.nim import generate_scene, is_available

if is_available():
    scene = generate_scene("A bold opening with fire and energy")
    # → {algorithm: "radial", palette: "carbon", seed: 4521, blocks: [...]}
```

### Fallback behavior

If `CEREBRAS_API_KEY` is not set, the AI section of the editor is hidden. The app works fully without it — manual scene creation is always available.

---

## Running Locally

```bash
# 1. Clone
git clone <repo-url> && cd storyframes

# 2. Install (uses uv for speed)
uv pip install -r requirements.txt

# 3. Set your NVIDIA NIM key (optional)
echo 'NVIDIA_API_CREDENTIALS=nvapi-your-key' >> .env.local

# 4. Run
uvicorn app:app --reload --port 8000

# 5. Open
open http://localhost:8000
```

The demo story is seeded automatically on first run. No setup needed.

---

## Deploying

### Option 1: Fly.io (recommended — free tier, simple)

```bash
# Install flyctl, then:
fly launch --dockerfile Dockerfile --name storyframes
fly secrets set NVIDIA_API_CREDENTIALS=nvapi-your-key
fly deploy
```

### Option 2: Railway / Render (zero-config)

Connect your repo. Both auto-detect the `Procfile`:

```
web: uvicorn app:app --host 0.0.0.0 --port $PORT
```

### Option 3: Docker (anywhere)

```bash
docker compose up
# → http://localhost:8000
```

### Option 4: VPS / bare metal

```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Behind nginx:

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
}
```

### Environment variables

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `NVIDIA_API_CREDENTIALS` | No | `""` | Enables AI-assisted generation (alt: `NIM_API_KEY`) |
| `NIM_MODEL` | No | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | Model on NVIDIA NIM |
| `PORT` | No | `8000` | Server port |

---

## Testing

```bash
python -m pytest tests/ -v
```

18 tests covering:
- **Core engine**: layout algorithms, determinism, palette resolution, rendering
- **Plugins**: database CRUD, auth (register/login/wrong password), billing limits

The core tests don't need a server or database — they test pure functions directly.

---

## Where to Go Next

### Short term
- [ ] Add more layout algorithms (spiral, mosaic, stack)
- [ ] Export scenes as PNG (html2image or playwright)
- [ ] Public sharing toggle (generate a shareable link)
- [ ] Keyboard shortcuts in the player (← → to navigate)

### Medium term
- [ ] Real Stripe integration for Pro tier
- [ ] Collaborative editing (websockets)
- [ ] Template library (save and reuse scene configurations)
- [ ] Custom palette creator

### Long term
- [ ] Video export (animate scene transitions)
- [ ] Plugin marketplace (community algorithms)
- [ ] API for third-party integrations
- [ ] Mobile app (React Native or Swift)

---

## The One-Sentence Pitch

**StoryFrames is what happens when you treat layout as a function of data — not a design decision.**
