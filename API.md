# StoryFrames API Reference

> **Reading this:** Start with [Concepts](#concepts). Then read [The Two Contexts](#the-two-contexts) to understand why some routes return HTML and others return redirects. Then drill into the endpoints you need.

---

## Concepts

### The data model

```
Story → [Scene] → [Block]
```

A **Story** is just an ordered list of scenes with a title and author. Nothing fancy.

A **Scene** is the core abstraction. It's a deterministic layout defined by:

| Input | What it does |
|-------|-------------|
| `seed` | A number. The DNA. Same seed + same algorithm = same layout, every time, on any device. |
| `algorithm` | The layout strategy. `golden` (recursive phi-split), `grid` (shuffled columns), `radial` (orbital). |
| `palette` | Color scheme. `carbon`, `ocean`, `moss`, `sunset`, `violet`, `amber`, `mono`. |
| `blocks[]` | Content units — headings, body, labels, stats, quotes. |

A **Block** is a content unit. Its `type` decides how it renders:

| Type | Renders as | Example |
|------|-----------|---------|
| `heading` | 46px, tight leading | "Every story is a shape" |
| `body` | 15px, relaxed leading, 52ch max | Paragraph text |
| `small` | 13px uppercase, tracked out | "GRID · SEED 4242" |
| `label` | 10px monospace uppercase | "seed 4242 · golden" |
| `stat` | 58px number + small label | "37 :: layouts" |
| `quote` | 56px mark + 28px text + citation | "The best compositions feel inevitable.::" |
| `image` | Placeholder box | ▢ |

### Determinism is the point

The layout engine is a **pure function**: `(seed, algorithm, blocks) → positioned cells`. No randomness (beyond the seed), no network calls, no side effects.

This means:
- **Shareable**: Send someone a seed. They get your exact layout.
- **No assets**: The browser renders everything. No images, no fonts, no CDN.
- **Reproducible**: A story from 2019 renders identically today.

---

## The Two Contexts

StoryFrames has **two kinds of routes** that look similar but behave differently:

### 1. Public routes — return HTML pages

These are full HTML documents. You'd visit them in a browser.

```
GET /                   → Landing page (marketing)
GET /story/{sid}        → Story player (filmstrip)
GET /login              → Login form
GET /register           → Registration form
GET /pricing            → Pricing page
```

### 2. API routes — return HTML fragments or redirects

These are meant to be called programmatically (via HTMX from the browser, or directly from a script). They return **partial HTML** (not full documents) or **redirects**.

```
POST /api/story              → 303 redirect to editor
POST /api/story/{sid}/scene  → HTML fragment (new scene)
GET  /story/{sid}/scene/{idx} → HTML fragment (scene swap)
POST /login                  → 303 redirect to /dashboard
POST /register               → 303 redirect to /dashboard
```

**Why redirects instead of JSON?** Because this is an HTMX app. The browser sends a form POST, the server creates a resource, then sends a `303 See Other` to the new URL. HTMX follows the redirect automatically. No client-side state management needed.

### How to tell them apart

- `/api/*` → API. Returns fragments or redirects.
- `/story/*/scene/*` → HTMX partial. Returns a fragment.
- Everything else → Full page.

---

## Authentication

Session-based via signed cookie. No tokens, no OAuth, no JWT.

### Flow

```
POST /login (email + password)
  ← 303 redirect + Set-Cookie: session=eyJ...

GET /dashboard
  ← Cookie: session=eyJ... (auto-sent by browser)
  ← 200 HTML page
```

### Errors

| Scenario | Response |
|----------|----------|
| Wrong password | `302 /login?error=invalid` |
| Email taken | `302 /register?error=email_taken` |
| Password too short | `302 /register?error=password_short` |
| Not authenticated | `302 /login` |

---

## Endpoints

### `POST /api/story`

Create a new story.

**Auth:** Required (redirects to /login if missing).

**Rate limit:** Free plan — 3 stories max. Pro — unlimited.

**Request:**
```http
POST /api/story HTTP/1.1
Content-Type: application/x-www-form-urlencoded

title=The+Shape+of+Water&author=you%40example.com
```

**Success — `303 See Other`:**
```http
HTTP/1.1 303 See Other
Location: /story/84729301/edit
```

The new story ID is in the redirect URL. No need to parse a response body.

**Failure — plan limit reached:**
```html
<div class="error-msg">Free plan limited to 3 stories. Upgrade to Pro for unlimited.</div>
```

This is a `200` with an error fragment (not a 4xx). HTMX will insert this into the page. Check for `.error-msg` in the response to detect failures.

---

### `POST /api/story/{sid}/scene`

Add a scene to a story. **Two modes:**

#### Mode 1: Manual

Provide all parameters explicitly.

```http
POST /api/story/84729301/scene HTTP/1.1
Content-Type: application/x-www-form-urlencoded

seed=4242&algorithm=golden&palette=ocean&caption=IV.+The+return&bt[]=heading&bt[]=body&bt[]=label&bx[]=The+Deep+Blue&bx[]=Where+light+bends.&bx[]=seed+4242+%C2%B7+golden
```

**Note on arrays:** `bt[]` and `bx[]` are parallel arrays. `bt[0]` pairs with `bx[0]`, etc. This is standard form-encoded array syntax.

#### Mode 2: AI-assisted

Provide `ai_prompt` instead. NVIDIA NIM suggests algorithm, palette, and copy.

```http
POST /api/story/84729301/scene HTTP/1.1
Content-Type: application/x-www-form-urlencoded

ai_prompt=A+calm+ocean+at+sunset+with+waves+and+a+distant+horizon
```

**Fallback behavior:** If `CEREBRAS_API_KEY` is not set, the app uses keyword matching (e.g. "ocean" → ocean palette, "orbit" → radial algorithm) and deterministic randomness. The endpoint still works — it just won't use the LLM.

**Response (both modes):**
```html
<div>
  <div class="stage-wrap" style="transform:scale(0.55);transform-origin:top left;">
    <!-- rendered scene canvas -->
  </div>
  <div class="t-mono" style="padding:0.25rem 0 1.5rem;">seed 4521 · radial · sunset</div>
</div>
```

This fragment is meant to be inserted into `#scenelist` via HTMX `afterbegin`.

---

### `GET /story/{sid}/scene/{idx}`

Get a scene as an HTML fragment. Used by HTMX for filmstrip navigation and prev/next.

```http
GET /story/demo/scene/2 HTTP/1.1
```

**Response:**
```html
<div>
  <div class="stage-wrap">
    <!-- rendered scene canvas (960×540) -->
  </div>
  <div class="controls">
    <button class="btn" hx-get="/story/demo/scene/1" hx-target="#stage">◀ Prev</button>
    <div id="count" class="count">3 / 4</div>
    <button class="btn" hx-get="/story/demo/scene/3" hx-target="#stage">Next ▶</button>
  </div>
</div>
```

The `hx-*` attributes on the controls are pre-configured. When you swap this into `#stage`, the prev/next buttons "just work" — they target `#stage` with the correct indices.

---

### `GET /story/{sid}`

Full story player page. Public for demo + public stories. Private stories require ownership.

```http
GET /story/demo HTTP/1.1
```

**Response:** Complete HTML document with:
- Filmstrip of scene thumbnails (clickable, HTMX-swipeable)
- Current scene rendered at full size
- Prev/next controls

---

### `POST /login` / `POST /register`

Establish a session.

```http
POST /login HTTP/1.1
Content-Type: application/x-www-form-urlencoded

email=you%40example.com&password=hunter2
```

**Success:** `303 /dashboard` + `Set-Cookie: session=...`

**Failure:** `302 /login?error=invalid` (login) or `302 /register?error=email_taken` (register)

---

## Error Handling

StoryFrames doesn't use HTTP error codes for business logic errors. Here's why:

| Error type | HTTP status | Body |
|-----------|-------------|------|
| Plan limit reached | `200` | `<div class="error-msg">...</div>` |
| Not your story | `200` | `<div class="error-msg">Forbidden</div>` |
| Not authenticated | `302` | redirect to `/login` |
| Wrong password | `302` | redirect to `/login?error=invalid` |
| Scene not found | `200` | `<div class="t-body">—</div>` |

**Why 200 for errors?** Because HTMX. When HTMX receives a `40xx` or `50xx`, it fires error events and doesn't swap the content. By returning `200` with an error fragment, HTMX inserts the error message into the page naturally. Check for `.error-msg` in responses to detect failures.

**Why 302 for auth?** Because you're not supposed to be on that page anyway. The server says "go log in" and the browser follows.

---

## Client Examples

### Create a scene (curl)

```bash
# Login first (save cookie)
curl -c cookies.txt -X POST http://localhost:8000/login \
  -d "email=you@example.com&password=hunter2" -L

# Create a story
curl -b cookies.txt -X POST http://localhost:8000/api/story \
  -d "title=My+First+Story&author=you%40example.com" -L

# Add a scene (manual)
curl -b cookies.txt -X POST http://localhost:8000/api/story/84729301/scene \
  -d "seed=4242&algorithm=golden&palette=ocean" \
  -d "bt[]=heading&bx[]=The+Deep+Blue" \
  -d "bt[]=body&bx[]=Where+light+bends+and+fades." \
  -d "bt[]=label&bx[]=seed+4242+%C2%B7+golden"

# Add a scene (AI-assisted)
curl -b cookies.txt -X POST http://localhost:8000/api/story/84729301/scene \
  -d "ai_prompt=A+bold+opening+with+fire+and+energy"
```

### Create a scene (JavaScript)

```js
async function addScene(storyId, prompt) {
  const form = new FormData();
  form.append('ai_prompt', prompt);

  const res = await fetch(`/api/story/${storyId}/scene`, {
    method: 'POST',
    body: new URLSearchParams(form),
    credentials: 'include',  // send session cookie
  });

  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.text();  // HTML fragment
}

// Usage
const html = await addScene('84729301', 'A calm ocean at sunset');
document.getElementById('scenelist').insertAdjacentHTML('afterbegin', html);
```

### Create a scene (Python)

```python
import urllib.request, urllib.parse

# Login
data = urllib.parse.urlencode({"email": "you@example.com", "password": "hunter2"}).encode()
req = urllib.request.Request("http://localhost:8000/login", data=data, method="POST")
# Handle redirect, capture cookie...

# Add scene via AI
data = urllib.parse.urlencode({
    "ai_prompt": "A calm ocean at sunset with waves"
}).encode()
req = urllib.request.Request(
    "http://localhost:8000/api/story/84729301/scene",
    data=data,
    method="POST",
    headers={"Cookie": "session=eyJ..."},
)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode()  # HTML fragment
```

---

## Rate Limits & Plan Enforcement

| Feature | Free | Pro |
|---------|------|-----|
| Stories | 3 | Unlimited |
| Scenes per story | 10 | Unlimited |
| Public sharing | ✗ | ✓ |
| AI-assisted generation | ✓ (with API key) | ✓ |
| Export | ✗ | ✓ |

Enforcement happens at the route level:
- `POST /api/story` → checks `can_create_story(user, count)`
- `POST /api/story/{sid}/scene` → checks `can_add_scene(user, scene_count)`

Both return `200` with an error fragment if the limit is hit. The upgrade CTA is in that fragment.

---

## Webhooks & Events

None — this is a synchronous HTMX app. Every request gets a response. No callbacks, no polling, no server-sent events.

---

## Changelog

### v1.0.0
- Initial API. Manual + AI-assisted scene creation.
- Session auth. Free/Pro tiers.
- HTMX-powered filmstrip playback.
