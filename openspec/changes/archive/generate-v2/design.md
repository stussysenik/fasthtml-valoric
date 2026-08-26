# Design: generate-v2

## Layer contract

| Layer | Artifact | Owner | Rule |
|---|---|---|---|
| L1 | prompt text | user | free text, any language |
| L2 | `SceneIntent` JSON | `app/core/intent.py` | closed schema; unknown keys dropped |
| L3 | cells | `app/core/engine.py` | pure `(seed, algorithm, blocks)` |
| L4 | component roles | `app/ui/` | Ark UI ARIA/keyboard contracts, server-rendered |
| L5 | tokens | CSS variables | Scandinavian set only |
| L6 | HTML + HTMX | FastHTML | no client framework |

L2 is the only place intelligence lives. L3–L6 stay deterministic.

## SceneIntent schema

```python
SceneIntent = {
    "algorithm": "golden" | "grid" | "radial",   # required
    "palette":   "carbon" | "ocean" | "moss" | "sunset"
               | "violet" | "amber" | "mono",      # required
    "seed":      int,                               # required, engine range
    "caption":   str,                               # ≤80 chars
    "blocks":    [ {"type": "heading"|"body"|"label"|"stat"|"quote"|"small",
                    "text": str} ],                 # 1..6 blocks
}
```

Extraction = one chat call with this schema as the response format. Validation
is mechanical: wrong enum value, out-of-range seed, >6 blocks, or unknown key →
one repair call naming the violation → still invalid → keyword fallback
(`app/core/cerebras.py` already has the vocabulary).

## Retrieval (optional)

When `faiss-cpu` imports: embed prompts (model-side embeddings via the same
OpenAI-compatible endpoint), index `(prompt_vec, seed, algorithm, palette)` of
past scenes, retrieve k=3 as few-shot context for the extraction call. When the
import or index build fails: skip retrieval, log once, behave exactly as today.
The index rebuilds from SQLite at startup; no second store of truth.

## White-label mapping (Ark UI contracts → server render)

| Role | Ark pattern adopted | Server element + class | Contract kept |
|---|---|---|---|
| dialog | dialog | `<dialog class="sheet">` | Esc closes, focus returns to opener, `aria-modal` |
| switch | switch | `<button role="switch" aria-checked>` toggle | Space/Enter flip, announced state |
| slider | slider | native `<input type="range">` | arrow keys step, `aria-valuetext` |
| tabs | tabs | buttons + `role="tablist"/tab/tabpanel` | arrow-key traversal |
| toast | toast | `aria-live="polite"` region | announced, auto-dismiss |

Each role is one function in `ui/`; a second implementation of a role is a defect.

## Failure surface

No key → AI section hidden, manual editor intact (unchanged). Key present but
API down → one retry, then fallback fragment labeled with the resolved params.
The user always receives a scene.
