"""
StoryFrames Routes — HTTP layer.

TWO CONTEXTS, clearly separated:

  1. LANDING (public)     → landing_page()  — marketing, editorial, big type
  2. PRODUCT (tool)       → product_page()  — functional, dense, clear

The landing page sells the idea. The product page is the tool.
They share design tokens (theme system) but have distinct layouts.

---
Route map:
    GET  /                   → Landing page (marketing)
    GET  /story/{sid}        → Product: story player
    GET  /story/{sid}/scene/{idx}  → HTMX partial: swap scene
    GET  /login              → Product: login form
    POST /login              → Process login
    GET  /register           → Product: signup form
    POST /register           → Process signup
    GET  /logout             → Clear session, redirect to /
    GET  /dashboard          → Product: user's stories
    GET  /new                → Product: new story form
    GET  /story/{sid}/edit   → Product: story editor
    POST /api/story          → JSON: create story
    POST /api/story/{sid}/scene → JSON: add scene (manual or AI)
    GET  /upgrade, /pricing  → Product: pricing page
"""

from fasthtml.common import *
from app.core import *
from app.plugins import *
from app.ui import *
from app.core.cerebras import is_available as cerebras_available, generate_scene as ai_generate_scene

# ---------------------------------------------------------------------------
# Public — LANDING PAGE (marketing, editorial)
# ---------------------------------------------------------------------------
def home_route(session):
    """Public landing page — marketing, not the tool."""
    stories = get_stories()
    return landing_page(stories)


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------
def login_get(session, error: str = None):
    """Login form — product context."""
    error_msg = None
    if error == "invalid":
        error_msg = Div("Invalid email or password. Please try again.", cls="error-msg", role="alert")

    nav = Nav(
        A("← Home", href="/", cls="btn btn-ghost"),
        A(APP_NAME, href="/", cls="nav-brand"),
        A("Sign up", href="/register", cls="btn btn-ghost"),
        theme_toggle(),
        cls="nav",
    )
    content = Div(
        H1("Welcome back", cls="t-headline"),
        P("Log in to your StoryFrames account.", cls="t-body"),
        error_msg,
        Form(
            Label("Email", Input(name="email", type="email", required=True, placeholder="you@example.com", aria_required="true")),
            Label("Password", Input(name="password", type="password", required=True, aria_required="true")),
            Button("Log in →", cls="btn btn-primary", style="margin-top:1rem;"),
            hx_post="/login", hx_swap="none",
            cls="stack-m",
        ),
        P(A("Create an account →", href="/register"), style="margin-top:1.5rem;font-size:0.9rem;"),
        cls="container-narrow",
        style="max-width:420px;margin:4rem auto;",
    )
    return product_page("Log in", nav, content)


def login_post(session, email: str, password: str):
    """Process login."""
    user = login_user(session, email, password)
    if not user:
        return Redirect("/login?error=invalid")
    return Redirect("/dashboard")


def register_get(session, error: str = None):
    """Registration form — product context."""
    error_msg = None
    if error == "password_short":
        error_msg = Div("Password must be at least 8 characters.", cls="error-msg", role="alert")
    elif error == "email_taken":
        error_msg = Div("That email is already registered. Try logging in.", cls="error-msg", role="alert")

    nav = Nav(
        A("← Home", href="/", cls="btn btn-ghost"),
        A(APP_NAME, href="/", cls="nav-brand"),
        A("Login", href="/login", cls="btn btn-ghost"),
        theme_toggle(),
        cls="nav",
    )
    content = Div(
        H1("Create your account", cls="t-headline"),
        P("Start building generative stories.", cls="t-body"),
        error_msg,
        Form(
            Label("Email", Input(name="email", type="email", required=True, placeholder="you@example.com", aria_required="true")),
            Label("Password", Input(name="password", type="password", required=True, minlength="8", placeholder="Min 8 characters", aria_required="true")),
            Button("Create account →", cls="btn btn-primary", style="margin-top:1rem;"),
            hx_post="/register", hx_swap="none",
            cls="stack-m",
        ),
        P(A("Already have an account? Log in →", href="/login"), style="margin-top:1.5rem;font-size:0.9rem;"),
        cls="container-narrow",
        style="max-width:420px;margin:4rem auto;",
    )
    return product_page("Sign up", nav, content)


def register_post(session, email: str, password: str):
    """Process registration."""
    if len(password) < 8:
        return Redirect("/register?error=password_short")
    try:
        register_user(session, email, password)
        return Redirect("/dashboard")
    except ValueError:
        return Redirect("/register?error=email_taken")


def logout_route(session):
    """Log out → public landing."""
    logout_user(session)
    return Response(status_code=303, headers={"Location": "/"})


# ---------------------------------------------------------------------------
# Dashboard (logged-in home) — PRODUCT
# ---------------------------------------------------------------------------
def dashboard_route(session):
    """User dashboard — the product's home screen."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user

    stories = get_stories()
    mine = {k: v for k, v in stories.items() if v.get('user_id') == user['id']}

    nav = Nav(
        A(APP_NAME, href="/", cls="nav-brand"),
        Div(
            Span(user['email'], cls="t-mono"),
            A("Logout", href="/logout", cls="btn btn-ghost"),
            theme_toggle(),
            cls="nav-links",
        ),
        cls="nav",
    )

    cards = [story_card(st, film_thumb) for st in mine.values()]
    content = [
        H1("Your stories", cls="t-headline"),
        P(f"{len(mine)} stories · {plan_limits(user)['price']} plan", cls="t-mono", style="margin-bottom:1.5rem;"),
        A("+ New story", href="/new", cls="btn btn-primary", style="margin-bottom:2rem;"),
    ] + (cards if cards else [empty_stories_state()])

    return product_page("Dashboard", nav, *content)


# ---------------------------------------------------------------------------
# Story player — PRODUCT
# ---------------------------------------------------------------------------
def story_player_route(session, sid: str):
    """Play a story — filmstrip view."""
    st = get_story(sid)
    if not st:
        return product_page("Not found",
            Nav(A("← Home", href="/", cls="btn btn-ghost"), A(APP_NAME, href="/", cls="nav-brand"), cls="nav"),
            H1("No such story.", cls="t-headline"))

    user = get_current_user(session)
    if not st.get('public') and st.get('id') != 'demo' and st.get('user_id') != (user.get('id') if user else None):
        return product_page("Private",
            Nav(A("← Home", href="/", cls="btn btn-ghost"), A(APP_NAME, href="/", cls="nav-brand"), cls="nav"),
            H1("This story is private.", cls="t-headline"))

    can_edit = user and st.get('user_id') == user.get('id')
    nav = Nav(
        A("← " + ("Dashboard" if user else "Home"), href="/dashboard" if user else "/", cls="btn btn-ghost"),
        A(APP_NAME, href="/", cls="nav-brand"),
        Div(
            *(A("Edit →", href=f"/story/{sid}/edit", cls="btn btn-primary"),) if can_edit else (),
            theme_toggle(),
            cls="nav-links",
        ),
        cls="nav",
    )

    content = (
        Article(
            H1(st['title'], cls="t-headline"),
            P(f"{len(st['scenes'])} scenes · by {st['author']}", cls="t-mono"),
            Div(
                Div(
                    render_scene(st['scenes'][0]) if st['scenes'] else Div("No scenes yet.", cls="t-body"),
                    id="stage", cls="stage-wrap",
                    role="region", aria_label="Scene viewer", aria_live="polite",
                ),
                Div(
                    Button("◀ Prev", cls="btn", hx_get=f"/story/{sid}/scene/{(len(st['scenes'])-1)%max(len(st['scenes']),1)}", hx_target="#stage", aria_label="Previous scene"),
                    Div("1 / " + str(len(st['scenes'])), id="count", cls="count"),
                    Button("Next ▶", cls="btn", hx_get=f"/story/{sid}/scene/{1%max(len(st['scenes']),1)}", hx_target="#stage", aria_label="Next scene"),
                    cls="controls",
                ),
                cls="stack-m",
            ),
            Div(
                *[film_thumb(s, i, sid, active=(i == 0)) for i, s in enumerate(st['scenes'])],
                cls="filmstrip",
                role="list", aria_label="Scene filmstrip",
            ),
        ),
        NotStr(PLAYER_KEYS_JS),
    )

    return product_page(st['title'], nav, *content)


PLAYER_KEYS_JS = """<script>
document.addEventListener('keydown', function(e) {
  var el = document.activeElement;
  if (el && ['INPUT', 'TEXTAREA', 'SELECT'].indexOf(el.tagName) !== -1) return;
  var btns = document.querySelectorAll('.controls button');
  if (!btns.length) return;
  if (e.key === 'ArrowLeft') { e.preventDefault(); btns[0].click(); }
  if (e.key === 'ArrowRight') { e.preventDefault(); btns[1].click(); }
});
</script>"""

def scene_partial_route(session, sid: str, idx: int):
    """HTMX partial — swap scene in player."""
    st = get_story(sid)
    if not st or not (0 <= idx < len(st['scenes'])):
        return Div("—", cls="t-body")

    scene, total = st['scenes'][idx], len(st['scenes'])
    return Div(
        Div(render_scene(scene), cls="stage-wrap"),
        Div(
            Button("◀ Prev", cls="btn", hx_get=f"/story/{sid}/scene/{(idx-1)%total}", hx_target="#stage"),
            Div(f"{idx+1} / {total}", id="count", cls="count"),
            Button("Next ▶", cls="btn", hx_get=f"/story/{sid}/scene/{(idx+1)%total}", hx_target="#stage"),
            cls="controls",
        ),
    )


# ---------------------------------------------------------------------------
# Editor routes — PRODUCT
# ---------------------------------------------------------------------------
def new_story_form_route(session):
    """New story form."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user

    nav = Nav(
        A("← Dashboard", href="/dashboard", cls="btn btn-ghost"),
        A(APP_NAME, href="/", cls="nav-brand"),
        theme_toggle(),
        cls="nav",
    )
    content = Div(
        H1("Start a new story", cls="t-headline"),
        P("Give it a title. Scenes come next.", cls="t-body"),
        Form(
            Label("Title", Input(name="title", required=True, placeholder="e.g. The Shape of Water", aria_required="true")),
            Label("Author", Input(name="author", value=user["email"])),
            Button("Create story →", cls="btn btn-primary", style="margin-top:1rem;"),
            hx_post="/api/story", hx_swap="none",
            cls="stack-m",
        ),
        cls="container-narrow",
    )
    return product_page("New story", nav, content)


def api_new_story_route(session, title: str, author: str = "anonymous"):
    """Create a new story."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user

    count = story_count(user['id'])
    allowed, msg = can_create_story(user, count)
    if not allowed:
        return Div(msg, cls="error-msg")

    import random
    sid = str(random.randint(10_000_000, 99_999_999))
    create_story(sid, title, author, user['id'])
    return Redirect(f"/story/{sid}/edit")


def story_editor_route(session, sid: str):
    """Edit a story — add scenes manually or via AI."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user

    st = get_story(sid)
    if not st:
        return product_page("Not found",
            Nav(A("← Dashboard", href="/dashboard", cls="btn btn-ghost"), cls="nav"),
            H1("No such story.", cls="t-headline"))
    if st.get('user_id') != user.get('id'):
        return product_page("Forbidden",
            Nav(A("← Dashboard", href="/dashboard", cls="btn btn-ghost"), cls="nav"),
            H1("Not your story.", cls="t-headline"))

    nav = Nav(
        A("← Player", href=f"/story/{sid}", cls="btn btn-ghost"),
        A(APP_NAME, href="/", cls="nav-brand"),
        Div(
            A("Open player →", href=f"/story/{sid}", cls="btn btn-primary"),
            theme_toggle(),
            cls="nav-links",
        ),
        cls="nav",
    )

    content = (
        H1(st['title'], cls="t-headline"),
        P("Add a scene. Tweak the seed, swap the algorithm, or describe it in words.", cls="t-body"),
        _share_control(sid, bool(st.get('public'))),
        Div(
            # Left: form
            Div(
                H3("New scene", cls="t-title"),
                editor_form(sid),
                cls="card",
                style="flex:1;min-width:0;",
            ),
            # Right: scene list
            Div(
                H3("Scenes", cls="t-title"),
                Div(
                    *[Div(
                        Div(render_scene(s), style="transform:scale(0.55);transform-origin:top left;"),
                        Div(f"seed {s['seed']} · {s['algorithm']} · {s['palette']}", cls="t-mono", style="padding:0.250rem 0 1.5rem;"),
                    ) for s in st['scenes']],
                    id="scenelist",
                ),
                cls="card",
                style="flex:1;min-width:0;",
            ),
            cls="grid-2",
        ),
    )

    return product_page(f"Edit — {st['title']}", nav, *content)


def api_story_delete_route(session, sid):
    """Owner deletes a story; demo is protected."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user
    if sid == DEMO_ID:
        return Div(P("Protected", cls="t-mono"), id=f"story-{sid}")
    st = get_story(sid)
    if not st or st.get('user_id') != user.get('id'):
        return Response(status_code=403)
    delete_story(sid)
    return Response(status_code=204)


def _share_control(sid, public):
    """One visibility command — Share / Unshare — swapping itself."""
    label = "Unshare" if public else "Share"
    return Form(
        Button(label, cls="btn", aria_pressed=str(public).lower()),
        hx_post=f"/api/story/{sid}/public",
        hx_swap="outerHTML", hx_target="this",
        id="sharectl",
    )


def api_story_public_route(session, sid):
    """Owner toggles public visibility; Pro-gated; self-swapping control."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user
    st = get_story(sid)
    if not st or st.get('user_id') != user.get('id'):
        return Response(status_code=403)
    allowed, _msg = require_pro(user)
    if not allowed:
        return upgrade_prompt("Public sharing")
    new_state = not st.get('public')
    set_public(sid, new_state)
    return _share_control(sid, new_state)


def api_add_scene_route(session, sid: str, seed: int, algorithm: str, palette: str,
                         caption: str = "", ai_prompt: str = "",
                         bt: list[str] = [], bx: list[str] = []):
    """Add a scene to a story — manual OR AI-assisted."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user

    st = get_story(sid)
    if not st or st.get('user_id') != user.get('id'):
        return Div("Forbidden")

    allowed, msg = can_add_scene(user, len(st['scenes']))
    if not allowed:
        return Div(msg, cls="error-msg")

    # AI-assisted path: if ai_prompt is provided, let Cerebras suggest the scene
    source = None
    if ai_prompt and cerebras_available():
        scene, source = ai_generate_scene(ai_prompt)
        add_scene(sid, scene)
        return _scene_added_fragment(sid, scene, source)

    # Manual path
    blocks = [{"type": t, "text": x} for t, x in zip(bt or [], bx or [])]
    if not blocks:
        blocks = [make_block("heading", "New scene"), make_block("label", f"seed {seed} · {algorithm}")]
    scene = make_scene(algorithm, seed, palette, caption, blocks)
    add_scene(sid, scene)
    return _scene_added_fragment(sid, scene)


def _scene_added_fragment(sid, scene, source=None):
    """Editor fragment: thumbnail + params line (+ source badge when degraded)."""
    badge = ""
    if source and source != "model":
        badge = Span(source, cls="t-mono", id="gen-source",
                     aria_label=f"generation source {source}")
    return Div(
        Div(render_scene(scene), style="transform:scale(0.55);transform-origin:top left;"),
        Div(
            Span(f"seed {scene['seed']} · {scene['algorithm']} · {scene['palette']}", cls="t-mono"),
            " " if badge else "",
            badge,
            style="padding:0.25rem 0 1.5rem;",
        ),
    )


# ---------------------------------------------------------------------------
# Pricing — PRODUCT
# ---------------------------------------------------------------------------
def upgrade_route(session):
    """Pricing page."""
    nav = Nav(
        A("← Dashboard", href="/dashboard", cls="btn btn-ghost"),
        A(APP_NAME, href="/", cls="nav-brand"),
        theme_toggle(),
        cls="nav",
    )
    content = Div(
        H1("Simple pricing", cls="t-headline"),
        P("Start free. Upgrade when you need more.", cls="t-body"),
        Div(
            # Free
            Div(
                H3("Free", cls="t-title"),
                Div("$0", style="font-size:2.5rem;font-weight:300;margin:0.75rem 0;"),
                P("For trying things out", cls="t-body"),
                Ul(
                    Li("3 stories"),
                    Li("10 scenes per story"),
                    Li("All layout algorithms"),
                    Li("No public sharing"),
                    style="list-style:none;padding:0;margin:1rem 0;font-size:0.9rem;color:var(--text-muted);",
                ),
                A("Current plan", href="/dashboard", cls="btn", style="width:100%;cursor:default;opacity:0.5;"),
                cls="card", style="flex:1;",
            ),
            # Pro
            Div(
                H3("Pro", cls="t-title"),
                Div("$12/mo", style="font-size:2.5rem;font-weight:300;margin:0.75rem 0;"),
                P("For serious storytellers", cls="t-body"),
                Ul(
                    Li("Unlimited stories"),
                    Li("Unlimited scenes"),
                    Li("All layout algorithms"),
                    Li("Public sharing links"),
                    Li("AI-assisted generation"),
                    Li("Export to HTML/PNG"),
                    style="list-style:none;padding:0;margin:1rem 0;font-size:0.9rem;color:var(--text-muted);",
                ),
                Form(
                    Button("Upgrade to Pro", cls="btn btn-primary", style="width:100%;"),
                    method="post", action="/api/upgrade",
                ),
                cls="card", style="flex:1;border-color:var(--accent);",
            ),
            style="display:flex;gap:1.5rem;margin-top:2rem;",
        ),
        cls="container-narrow",
    )
    return product_page("Pricing", nav, content)


def api_upgrade_route(session):
    """Activate Pro for the session user."""
    user = get_current_user(session)
    if not user:
        return Redirect("/login")
    activate_pro(user['id'])
    return Redirect("/dashboard")


def _pricing_card(name, price, tagline, features, cta, cta_href, highlight=False):
    return Div(
        H3(name, cls="t-title"),
        Div(price, style="font-size:2.5rem;font-weight:300;margin:0.75rem 0;"),
        P(tagline, cls="t-body"),
        Ul(*[Li(f) for f in features],
           style="list-style:none;padding:0;margin:1rem 0;font-size:0.9rem;color:var(--text-muted);"),
        A(cta, href=cta_href, cls="btn " + ("btn-primary" if highlight else ""), style="width:100%;"),
        cls="card", style="flex:1;" + ("border-color:var(--accent);" if highlight else ""),
    )


# ---------------------------------------------------------------------------
# Editor form (used by story_editor_route)
# ---------------------------------------------------------------------------
def editor_form(sid: str):
    """Render the new scene editor form — manual + AI-assisted."""
    import random
    pal_opts = "\n".join(f'<option value="{n}">{n}</option>' for n, *_ in PALETTES)
    algo_opts = "\n".join(f'<option value="{a}">{a}</option>' for a in ALGORITHMS)

    ai_section = Div(
        Div("— or describe your scene —", cls="t-mono", style="text-align:center;margin:1.5rem 0 0.5rem;color:var(--text-faint);"),
        Textarea(
            name="ai_prompt",
            placeholder="e.g. A calm ocean scene with waves and a distant horizon",
            style="min-height:60px;resize:vertical;",
            aria_label="AI scene description",
        ),
        Button("✨ Generate with AI", cls="btn btn-primary", style="margin-top:0.5rem;width:100%;",
               hx_post=f"/api/story/{sid}/scene",
               hx_include="[name='ai_prompt']",
               hx_target="#scenelist", hx_swap="afterbegin"),
        style="margin-top:1rem;",
    ) if cerebras_available() else Div()

    return Form(
        # Manual controls
        Div(
            Label("Seed", Input(name="seed", type="number", value=str(random.randint(100, 999)), aria_label="Scene seed number")),
            Label("Algorithm", Select(NotStr(algo_opts), name="algorithm", aria_label="Layout algorithm")),
            Label("Palette", Select(NotStr(pal_opts), name="palette", aria_label="Color palette")),
            Label("Caption", Input(name="caption", placeholder="Scene caption", aria_label="Scene caption")),
            cls="form-row",
        ),
        # Block inputs
        Div(
            Table(
                Thead(Tr(Th("type", style="text-align:left"), Th("text", style="text-align:left"))),
                Tbody(
                    Tr(Td(Input(value="heading", name="bt", style="width:90px;", aria_label="Block type 1")),
                       Td(Textarea("Title here", name="bx", style="min-height:48px;", aria_label="Block text 1"))),
                    Tr(Td(Input(value="body", name="bt", style="width:90px;", aria_label="Block type 2")),
                       Td(Textarea("Body copy.", name="bx", style="min-height:48px;", aria_label="Block text 2"))),
                    Tr(Td(Input(value="label", name="bt", style="width:90px;", aria_label="Block type 3")),
                       Td(Textarea("seed · algo", name="bx", style="min-height:48px;", aria_label="Block text 3"))),
                ),
                style="margin:1rem 0;width:100%;",
            ),
            style="overflow:hidden;",
        ),
        # Submit manual
        Div(
            Button("Add scene →", cls="btn btn-primary", style="margin-top:0.5rem;"),
            Span(cls="spinner htmx-indicator"),
            style="display:flex;align-items:center;gap:0.75rem;",
        ),
        # AI section
        ai_section,
        hx_post=f"/api/story/{sid}/scene", hx_target="#scenelist", hx_swap="afterbegin",
    )
