# Tasks: close-product-gaps

One slice per task, each <100 LOC, each lands green (`pytest tests/ -q` plus
manual check). Never commit mid-edit.

- [ ] 1. **billing** — `plugins/billing.py`: `activate_pro(user)` sets plan row;
       `routes`: register `POST /api/upgrade` → flip session user to pro,
       redirect `/dashboard`; pricing card href becomes a real form button.
       Test: free user posts upgrade → `plan_limits(user)['name'] == 'pro'`;
       unauthenticated post redirects `/login`.
- [ ] 2. **sharing** — `db.py`: `set_public(sid, flag)`; editor gains a
       Pro-gated toggle posting `POST /api/story/{sid}/public`; free users get
       the existing upgrade fragment (`require_pro`). Player already honors
       `public` — verify only.
       Test: owner toggles → anonymous GET `/story/{sid}` returns 200 scene
       markup; non-owner post → Forbidden.
- [ ] 3. **stories** — `routes`: `DELETE /api/story/{sid}` (owner-only, refuses
       `demo`), wired to a Delete command on each dashboard card with an HTMX
       confirm.
       Test: delete removes row (`get_story` → None); demo delete refused.
- [ ] 4. **player** — initial page controls point at `(len-1)%total` and
       `1%total`; `keydown` listener (15 lines inline JS) dispatches the same
       HTMX GETs for ArrowLeft/ArrowRight when no input is focused.
       Test: rendered HTML of `/story/demo` contains `scene/{last}` on Prev;
       keyboard script present once.
