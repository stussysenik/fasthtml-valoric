# stories — deletion

`delete_story()` exists and is tested at the plugin layer but no HTTP surface
reaches it. Users cannot remove anything they create.

## ADDED Requirements

### Requirement: Owner deletes a story from the dashboard
Each dashboard card SHALL carry a Delete command issuing
`DELETE /api/story/{sid}` after confirmation; success removes the row and the
card leaves the grid in one swap.

#### Scenario: Delete own story
- **GIVEN** an owner on `/dashboard`
- **WHEN** they confirm Delete on one of their stories
- **THEN** `get_story(sid)` returns None afterward and the card is gone

### Requirement: The demo story is protected
`DELETE /api/story/demo` SHALL always be refused, regardless of caller.

#### Scenario: Demo survives
- **GIVEN** any authenticated user, including admin-grade owners
- **WHEN** they delete `demo`
- **THEN** refusal fragment renders and the story remains

### Requirement: Only the owner deletes
Non-owners and anonymous callers SHALL be refused without mutation.

#### Scenario: Wrong user
- **GIVEN** a different authenticated user
- **WHEN** they issue DELETE for a story they do not own
- **THEN** Forbidden, row intact

## Design constraints

Command string `Delete` with the browser-native confirm; no modal chrome, no
red theming beyond the existing danger token if one exists.
