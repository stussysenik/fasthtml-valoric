# generate — extraction transport (MODIFIED: provider)

## MODIFIED Requirements

### Requirement: The user always receives a scene
Model failure, invalid-after-repair output, and missing API credentials SHALL
all resolve through the deterministic keyword fallback within one request.
The transport SHALL be NVIDIA NIM (`integrate.api.nvidia.com`, OpenAI-compatible)
keyed by `NVIDIA_API_CREDENTIALS` (fallback `NIM_API_KEY`), model set by
`NIM_MODEL` (default `google/gemma-4-31b-it`). A malformed model reply that is
recoverable JSON-in-prose SHALL be salvaged by extracting the outermost JSON
object before the repair round is spent.

#### Scenario: API down mid-session
- **GIVEN** NIM unreachable or no credential configured
- **WHEN** Generate fires on "calm ocean at dusk"
- **THEN** a valid scene renders whose `seed·algorithm·palette` line is visible,
  produced locally in <100ms

## Design constraints

Scandinavian law holds; the editor fragment and its strings are unchanged by
this change. Model identity is configuration, never code.
