# Tasks: nim-provider

- [ ] 1. `app/core/nim.py` — transport + extraction loop moved from
       cerebras.py; env `NVIDIA_API_CREDENTIALS` | `NIM_API_KEY`; `NIM_MODEL`
       default `google/gemma-4-31b-it`; JSON-in-prose salvage in `_parse_json`.
       Delete `app/core/cerebras.py`. Tests re-pointed, all green offline.
- [ ] 2. Docs + config surface — BUILD.md §Cerebras Integration → §NVIDIA NIM,
       env table rows, API.md auth note; `.env.local` gains `NIM_MODEL` line.
       Live smoke: real `generate_scene("calm ocean at dusk")` returns
       `source == "model"` without printing the key.

Each task lands green (`pytest tests/ -q`); commit per task on a feature branch.
