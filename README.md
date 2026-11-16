# StoryFrames

**Generative layout stories — author scenes, each one grows from a seed + algorithm.**

A microkernel web app built with FastHTML. One core engine, plugin-based features, Scandinavian design, deployment-ready.

## What it is

Each **story** is an ordered chain of **scenes**. Each **scene** is a procedural layout grown from a seed, an algorithm, and content blocks:

- **Golden** — recursive phi-ratio subdivision
- **Grid** — shuffled column/row fill
- **Radial** — blocks orbiting a gravitational center
- **Spiral** — Fibonacci curve, organic flow
- **Mosaic** — irregular tiles, stained-glass packing
- **Stack** — horizontal bands, editorial rhythm

Seeded → reproducible → shareable. HTMX drives the filmstrip.

## Architecture (Microkernel)

```
app/
├── core/          ← Microkernel: pure layout engine + renderer
├── plugins/       ← Feature extensions (db, auth, billing)
├── routes/        ← Thin HTTP layer
├── ui/            ← Scandinavian design system + theme
└── __init__.py    ← App factory + route registration
```

The **core** has zero HTTP/DB/auth dependencies — it's a pure function library. Everything else is a plugin.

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
# 71 tests: core engine + plugins
```

## Deploy

```bash
# Docker
docker compose up

# Fly.io
fly launch --dockerfile Dockerfile && fly deploy

# Railway / Render (auto-detects Procfile)
```

## Pricing

| | Free | Pro |
|---|---|---|
| Stories | 3 | Unlimited |
| Scenes/story | 10 | Unlimited |
| Algorithms | All | All |
| Public sharing | ✗ | ✓ |
| **Price** | **$0** | **$12/mo** |

## Routes

| Path | What |
|------|------|
| `/` | Landing — marketing |
| `/story/{sid}` | Player — filmstrip playback |
| `/login`, `/register` | Auth |
| `/dashboard` | User's stories |
| `/new`, `/story/{sid}/edit` | Create & edit stories |
| `/upgrade` | Pricing page |
| `/api/story`, `/api/story/{sid}/scene` | JSON API |
