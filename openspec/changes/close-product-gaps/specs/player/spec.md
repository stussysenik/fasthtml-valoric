# player — filmstrip navigation

BUILD.md: "HTMX drives the filmstrip." The initial player render breaks that
promise: both transport controls point at scene 0
(`app/routes/__init__.py:210,212`). Partials re-render correct indices only
after the first thumbnail click.

## MODIFIED Requirements

### Requirement: Transport controls work on first paint
The initial player page SHALL render Prev targeting `(len-1) % total` and Next
targeting `1 % total` — identical markup to what the partial route emits for
those indices.

#### Scenario: First click advances
- **GIVEN** `/story/demo` freshly loaded (4 scenes)
- **WHEN** the Next control is activated before any other interaction
- **THEN** scene 2 swaps into `#stage` with counter `2 / 4`

### Requirement: Keyboard mirrors the controls
ArrowLeft/ArrowRight SHALL dispatch the same HTMX requests as Prev/Next when
no text input or textarea has focus.

#### Scenario: Arrows navigate
- **GIVEN** the player focused, no field focused
- **WHEN** ArrowRight then ArrowLeft fire
- **THEN** stage shows scene 2 then scene 1, counters updated each time

## Design constraints

Whitespace and typography unchanged; the transport row keeps its current three
cells (Prev · count · Next). The keyboard listener is inline, ≤15 lines, and
adds no dependency.
