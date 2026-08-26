# sharing — public stories

README prices "Public sharing ✓" as the Pro headline. The flag exists
(`stories.public`), the player enforces it; only the write path is missing.

## ADDED Requirements

### Requirement: Owner toggles visibility from the editor
The story editor SHALL expose one toggle posting
`POST /api/story/{sid}/public`; the story's `public` value flips and the
control reflects the new state in the same swap.

#### Scenario: Make public, open anonymously
- **GIVEN** an owner viewing their private story's editor
- **WHEN** they activate Share, then request `/story/{sid}` without a session
- **THEN** the player renders the first scene instead of "This story is private."

### Requirement: Sharing is a Pro capability
A free-plan owner activating the toggle SHALL receive the existing upgrade
fragment (`require_pro`) with no state change.

#### Scenario: Free plan refused cleanly
- **GIVEN** a free-plan owner
- **WHEN** they activate Share
- **THEN** the fragment names Pro and `public` remains unchanged

### Requirement: Non-owners cannot change visibility
Any request from a non-owner SHALL be refused without mutation.

#### Scenario: Stranger forges a post
- **GIVEN** another authenticated user
- **WHEN** they post to `/api/story/{sid}/public`
- **THEN** response is Forbidden and the flag is untouched

## Design constraints

One command string: `Share` (off) / `Unshare` (on) — neutral voice. No share
counts, no copy-link affordance until a change adds it.
