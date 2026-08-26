# Proposal: close-product-gaps

## Why

The product shape (README pricing, BUILD.md) promises a revenue loop and sharing
that the code cannot perform. Verified 2026-08-26, runtime + source:

| Claim | Evidence it is missing |
|---|---|
| Pro tier $12/mo | Pricing CTA posts `/api/upgrade`; route never registered → **404** (`app/__init__.py` registers GET-only pages; `app/routes/__init__.py:435`) |
| Public sharing (Pro) | `stories.public` exists and the player enforces it (`app/plugins/db.py:45`, `app/routes/__init__.py:182`) — no route or UI ever writes it; `create_story` inserts `public=0` |
| Story management | `delete_story()` tested but wired to zero routes (`app/plugins/db.py:163`) |
| Player playback | Initial page renders Prev **and** Next both pointing at scene 0 (`app/routes/__init__.py:210,212`) |

Displayed-means-ready violation: the Upgrade button renders and does not act.

## What Changes

Four capabilities, each a vertical slice:

- **billing** — `POST /api/upgrade` flips the session user's plan to `pro`
  (demo-grade activation; real Stripe stays out of scope).
- **sharing** — owner toggles a story public from the editor; player honors it.
- **stories** — delete own story from dashboard; demo story undeletable.
- **player** — first-render controls carry correct wrap indices; ←/→ keys navigate.

## Non-goals

Stripe checkout/webhooks · scene edit/delete/reorder after creation · PNG/HTML
export · more algorithms · collaborative editing.

## Control / response / latency

Every task: one click or keypress → server round-trip → visible state change in
one HTMX swap or redirect. No spinners beyond the existing `.htmx-indicator`.
