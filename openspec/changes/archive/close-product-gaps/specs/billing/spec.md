# billing — plan activation

The pricing page sells Pro; nothing can grant it. This spec closes that loop
without payment infrastructure.

## ADDED Requirements

### Requirement: Upgrade activates the session user's plan
`POST /api/upgrade` SHALL set the authenticated user's plan to `pro` and
redirect to `/dashboard`. The route SHALL be registered before the page that
links to it renders its CTA (displayed-means-ready).

#### Scenario: Free user upgrades
- **GIVEN** a logged-in free-plan user
- **WHEN** they submit the upgrade control on `/upgrade`
- **THEN** a 303 to `/dashboard` follows, `plan_limits(user)['name'] == 'pro'`,
  and the dashboard counter reads the unlimited plan

### Requirement: Upgrade requires a session
An unauthenticated upgrade attempt SHALL redirect to `/login`, never error.

#### Scenario: Anonymous visitor
- **GIVEN** no session cookie
- **WHEN** `POST /api/upgrade`
- **THEN** response is a redirect to `/login`

## Design constraints

Scandinavian law: the pricing cards keep their current two-column restraint;
the Pro CTA string stays `Upgrade to Pro` (≤2-word command + noun). No badges,
counters, or urgency devices.
