# StoryFrames — Working Agreement

Adapted from `~/Desktop/valoric/CLAUDE.md` behavior mechanisms, sized to this tree.

## Session Start (mandatory)

- **Read `BUILD.md` first** — product shape, architecture, theme system, API reference, roadmap.
  Then `openspec/config.yaml` context and any `openspec/changes/*/tasks.md` in flight.
- Never re-ask direction the docs already answer.

## Spec-Driven Workflow — OpenSpec is the default

Every non-trivial change opens an OpenSpec change before code is touched:
`openspec/changes/<name>/` with `proposal.md` + `specs/<capability>/spec.md`
(SHALL + GIVEN/WHEN/THEN) + `tasks.md`. One subsystem = one living spec under
`openspec/specs/<capability>/` after archive.

**Three roles, never mixed in one session:** Teacher writes one change, zero code;
Student implements exactly one approved change, task by task, stops on ambiguity;
Scholar studies libraries and writes findings, no spec text. Standing approval:
a change the roadmap already implies is approved on sight — open it, spec it,
implement it; the user vetoes after, reading a working thing.

A change closes when tasks are green AND its scenarios pass. Implementation
without a spec is rework; a spec without implementation is paper.

## Displayed-Means-Ready (hard rule)

Anything rendered is wired and working when seen. A visible control acts or it
does not ship. Proven failure this rule exists for: the pricing page rendered an
Upgrade button POSTing to an unregistered route (404). If it is not ready, it is
not displayed — no mock states, no dead buttons.

## Scandinavian Law — the design does the talking

From BUILD.md §The Theme System, normative in every spec:

1. **Restraint** — nothing decorative without purpose. Removal beats addition.
2. **Whitespace is material**, not absence.
3. **Typography does the heavy lifting** — one family (Inter), five sizes, no new fonts without a change.
4. **Function determines form** — landing sells (editorial scale), product works (dense tool).
5. **One accent** (`--accent: #FF5A1F`) — the single loud thing on screen.

**Neutral chrome voice.** Every UI string is exactly one of: noun (`Stories`),
value (`3 / 10`), command ≤2 words (`New story`, `Share`). Forbidden: second
person, explanation of what a control is for, roadmap state ("coming soon"),
apology, exclamation, emoji-as-chrome. Empty states show real structure, not sentences about the future.

## Extraction-First Doctrine

The deep-learning ability of this project IS the prompt→scene extractor; ~90%
of intelligence effort belongs there. Layers are fixed; each layer has one owner:

| Layer | Artifact | Owner |
|---|---|---|
| L1 prompt | natural-language text | user |
| L2 intent | `SceneIntent` (validated schema) | extraction pipeline |
| L3 layout | `(seed, algorithm, blocks)` → cells | app/core (pure) |
| L4 components | white-label roles w/ ARIA contracts | ui/ |
| L5 tokens | Scandinavian CSS variables | ui/theme |
| L6 render | server HTML + HTMX | FastHTML |

White-label component contracts derive from Ark UI's headless patterns (dialog,
slider, switch, tabs…): we adopt their ARIA/keyboard contracts and map each role
to a server-rendered element + CSS class. We never import a JS component library.

SOTA Meta Python libs where they pay, optional and off by default:
`faiss-cpu` (retrieval over seeded scenes for few-shot seed selection),
LLM access via OpenAI-compatible API (Cerebras today; llama-compatible endpoints
tomorrow). Vision models (SAM/DINO) are non-goals — the product renders no images.

## Naming Convention

Short names, no type suffixes: `get_story` not `fetch_story_by_id`;
`plan_limits` not `get_plan_limits_for_user`. Case encodes category: PascalCase
modules/components, lowercase functions/ids, UPPER constants. A name is legal if
one bare-word grep returns the concept and all its uses.

## Token Discipline

Read slices (`offset`/`limit`), never whole files unless editing everywhere.
Grep first, read once. Filter command output through `tail`/`head`. Verify cheap
(one touched test) before cumulative (`pytest tests/`). Land at a checkbox, never
mid-edit. Budget per task ≈ one atomic batch (<100 LOC diff); more means decompose.

## Decision Model & Communication

Claude decides process, user vetoes; creative outcomes gate on user review.
Lead with the answer in one sentence; bullets carry one conclusion each.
State results after acting, never narrate before. **Every reply ends with the
user's next move**: exactly one fork, recommendation named first.
