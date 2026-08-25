# StoryFrames

A generative-layout storybuilder in FASTHTMX. One file, zero databases — stories are "keyframes in a movie."

Each **story** is an ordered chain of **scenes**. Each **scene** is a procedural layout grown from a seed, an algorithm, and a handful of content blocks. Three algorithms, all pure Python:

- **Golden** — recursive phi-ratio subdivision
- **Grid** — shuffled column/row fill
- **Radial** — blocks orbiting a gravitational center

Seeded so every layout is reproducible and shareable. HTMX drives the filmstrip — click a thumbnail, the canvas swaps scenes with no reload.

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Then open [http://localhost:5001](http://localhost:5001).

## Deploy

```bash
# Railway / Render / any Procfile host
web: uvicorn app:app --host 0.0.0.0 --port $PORT
```

## Routes

| Path | What |
|------|------|
| `/` | Home — all stories |
| `/new` | Create a new story |
| `/api/story` | POST — create story |
| `/story/{sid}` | Player — filmstrip playback |
| `/story/{sid}/scene/{idx}` | HTMX partial — swap scene |
| `/story/{sid}/edit` | Editor — add scenes live |
| `/api/story/{sid}/scene` | POST — add scene to story |

## How it works

1. **Create** a story on `/new`
2. **Add scenes** in the editor — pick a seed, algorithm, palette, and blocks (heading, body, quote, label, stat)
3. **Play** the story — scenes render as absolutely-positioned canvases, thumbnails swap via HTMX

All state is in-memory and seeded with a demo story. No AI, no database — just algorithms and math.
