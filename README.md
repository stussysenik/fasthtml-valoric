# StoryFrames

A seed plus an algorithm grows each scene in this procedural layout app.

**Reviewed 2026-11-27** · 2026-08-25 → 2026-11-16 · 26 commits

- **What it is** — FastHTML microkernel with six layout algorithms and a filmstrip player
- **Focus** — making generated editorial layouts reproducible and shareable from one seed
- **Learning outcome** — separating geometry from HTTP so layout rules stay pure and testable
- **Innovation** — the core engine imports no HTTP, DB or auth code; billing and persistence live only in plugins
- **Build** — 83 days, 26 commits

## Screenshots / evidence

No captured visual surface — no screenshots were committed for the layout renderer.

## Run

```sh
uv pip install -r requirements.txt
python app.py
python -m pytest tests/ -v
docker compose up
```

## Details

- Golden, Grid, Radial, Spiral, Mosaic and Stack are the six seeded algorithms
- Extraction into `SceneIntent` carries most of the intelligence; NIM and Cerebras back that step
