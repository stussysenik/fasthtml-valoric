# Proposal: nim-provider

Cerebras + llama3.1-8b is the current L2 transport. The user directs the
extraction pipeline onto NVIDIA NIM with a 2026-era medium multimodal model,
keyed by `NVIDIA_API_CREDENTIALS`. Verified: key exists in `.env.local`
(key-name scan only); NIM chat endpoint is OpenAI-compatible at
`https://integrate.api.nvidia.com/v1/chat/completions`; catalog offers
non-llama multimodal mid-tier models.

## Why

- Extraction quality ceiling rises (Gemma 4 31B VLM ≫ llama3.1-8b on
  instruction-following and JSON discipline) while staying "medium" tier —
  latency and cost stay compatible with an interactive editor.
- Provider swap is configuration, not architecture: design.md already fixed
  the contract (prompt → validated SceneIntent). Only the transport moves.
- B2B posture: NVIDIA NIM is the enterprise inference surface; credentials
  management matches what ops teams already run.

## Model default

`google/gemma-4-31b-it` — multimodal (vision-language) Gemma 4 line, the
catalog's recommended budget tier for simple structured tasks; not llama;
swappable via `NIM_MODEL` (e.g. `nvidia/nemotron-3-nano-omni`,
`qwen/qwen3-next-80b-a3b-instruct`) without code change.

## Non-goals

- Vision input paths (the product renders no images; multimodality is
  headroom, not a feature).
- Streaming, tool calling, response_format params — the validate/repair/
  fallback loop is the JSON safety net, provider-independent.
- Keeping the Cerebras module. One way: `app/core/nim.py` replaces it whole
  (Unix philosophy; no dual-provider abstraction for two providers).

## Impact

`app/core/cerebras.py` deleted; `app/core/nim.py` owns transport +
extraction loop; routes import renamed; tests re-pointed; BUILD.md/API.md
env docs updated. Public function names (`is_available`, `generate_scene`)
unchanged — zero route-layer logic changes beyond imports.
