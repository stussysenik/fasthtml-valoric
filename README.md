# StoryFrames

**Generative layout stories — author scenes, each one grows from a seed + algorithm.**

A microkernel web app built with FASTHTMX. One core engine, plugin-based features, professional UI, deployment-ready.

## What it is

Each **story** is an ordered chain of **scenes**. Each **scene** is a procedural layout grown from a seed, an algorithm, and content blocks. Three algorithms, pure Python:

- **Golden** — recursive phi-ratio subdivision
- **Grid** — shuffled column/row fill
- **Radial** — blocks orbiting a gravitational center

Seeded → reproducible → shareable. HTMX drives the filmstrip.

## Architecture (Microkernel)

```
app/
├── core/          ← Microkernel: pure layout engine + renderer
│   ├── engine.py    · (seed, algorithm, blocks) → positioned cells
│   └── renderer.py  · cells → FastHTML components
├── plugins/       ← Feature extensions (independent, swappable)
│   ├── db.py        · SQLite persistence
│   ├── auth.py      · Session-based auth (PBKDF2)
│   └── billing.py   · Free/Pro tier enforcement
├── routes/        ← Thin HTTP layer (wires core + plugins)
├── ui/            ← MonsterUI design system + theme
└── __init__.py    ← App factory + route registration
```

The **core** has zero HTTP/DB/auth dependencies — it's a pure function library. Everything else is a plugin.

## Pricing

| | Free | Pro |
|---|---|---|
| Stories | 3 | Unlimited |
| Scenes/story | 10 | Unlimited |
| Algorithms | All | All |
| Public sharing | ✗ | ✓ |
| **Price** | **$0** | **$12/mo** |

## Run it

```bash
# Install
uv pip install -r requirements.txt

# Run
python app.py
# → http://localhost:5001
```

## Test

```bash
python -m pytest tests/ -v
# 18 tests: core engine + plugins
```

## Deploy

```bash
# Docker
docker compose up

# Railway / Render (Procfile)
web: uvicorn app:app --host 0.0.0.0 --port $PORT

# CI/CD: push to main → auto-deploy
```

## Git Workflow

- `main` — always deployable, CI runs on push
- `microkernel-v1` — feature branch (this work)
- Features → PR → review → merge to main → deploy

## Routes

| Path | What |
|------|------|
| `/` | Home — public stories |
| `/story/{sid}` | Player — filmstrip playback |
| `/story/{sid}/scene/{idx}` | HTMX partial — swap scene |
| `/login`, `/register` | Auth |
| `/dashboard` | User's stories |
| `/new`, `/story/{sid}/edit` | Create & edit stories |
| `/upgrade` | Pricing page |
| `/api/story`, `/api/story/{sid}/scene` | JSON API |
