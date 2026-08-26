# Proposal: generate-v2 — extraction-first pipeline

## Why

The deep-learning ability of this product is turning a sentence into a scene.
Today that ability is one function, `app/core/cerebras.py:generate_scene`,
returning an unvalidated flat dict behind `is_available()`:

- No closed schema — the LLM's keys go straight into the scene dict.
- One-shot, no repair: malformed output silently becomes layout input.
- No memory: every prompt starts cold; good seeds are never reused.
- Hidden entirely when the key is absent instead of degrading visibly.

Per the working agreement, ~90% of intelligence effort belongs in this
pipeline (L1→L2). Everything downstream is already pure and tested.

## What Changes

- **`SceneIntent`** — a closed, validated schema (algorithm ∈ 3, palette ∈ 7,
  typed blocks) between the prompt and the core. The LLM proposes values;
  validation admits or refuses them. Unknown parameters are dropped, not guessed.
- **One repair round** on invalid output, then deterministic keyword fallback.
- **Retrieval** (optional): `faiss-cpu` index over seeded past scenes for
  few-shot seed selection when installed; identical behavior without it.
- **White-label component contracts** in `ui/`: each interactive role maps an
  Ark UI headless pattern (its ARIA/keyboard contract) to a server-rendered
  element + CSS class. No JS component library is imported.

## Non-goals

Images/assets of any kind · vision models (SAM/DINO) · React/Vue runtime ·
multi-scene generation from one prompt · streaming.

## Control / response / latency

User types a description → Generate → scene fragment appears in the editor list.
Budget: ≤2 model round-trips; fallback path completes locally in <100ms.
