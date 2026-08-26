# generate — prompt → SceneIntent

## ADDED Requirements

### Requirement: Intent is closed and validated
Every LLM response SHALL pass through `validate()` against the `SceneIntent`
schema before any core function consumes it. Values outside the closed sets
(algorithms, palettes, block types) SHALL be refused at this boundary, never
coerced silently.

#### Scenario: Hallucinated parameter dropped
- **GIVEN** a model reply naming `"algorithm": "spiral"` and a stray `"font"` key
- **WHEN** validation runs
- **THEN** violations name both, the pipeline issues its one repair round, and
  no scene is built from unvalidated data

### Requirement: The user always receives a scene
Model failure, invalid-after-repair output, and missing API access SHALL all
resolve through the deterministic keyword fallback within one request.

#### Scenario: API down mid-session
- **GIVEN** Cerebras unreachable
- **WHEN** Generate fires on "calm ocean at dusk"
- **THEN** a valid scene renders whose `seed·algorithm·palette` line is visible,
  produced locally in <100ms

### Requirement: Same inputs, same intent
For identical prompt, model version, retrieval context, and corpus snapshot,
extraction SHALL return identical intent bytes.

#### Scenario: Replay determinism
- **GIVEN** one recorded prompt and fixed mock transport
- **WHEN** extraction runs twice
- **THEN** both intents serialize identically

### Requirement: Retrieval degrades to zero
When `faiss-cpu` or embeddings are unavailable the pipeline SHALL produce
identical results to a cold index — no errors surfaced, one log line at most.

#### Scenario: Dependency absent
- **GIVEN** faiss not installed
- **WHEN** Generate runs
- **THEN** output matches the pre-retrieval path exactly

## ADDED Requirements — component contracts (L4)

### Requirement: Roles carry their ARIA contract
Each white-label role (dialog, switch, slider, tabs, toast) SHALL render the
ARIA attributes and keyboard behavior of its adopted Ark UI pattern on
server-rendered elements, with no JS component library.

#### Scenario: Switch announces state
- **GIVEN** the editor's Share control rendered by the switch role
- **WHEN** inspected
- **THEN** it is `<button role="switch" aria-checked="…">`, flips on
  Space/Enter, and its label is a single command word

## Design constraints

Scandinavian law holds across every scenario above: fragments inherit theme
variables, one accent, Inter-only type scale; new chrome strings obey the
neutral voice (noun / value / command).
