"""
StoryFrames Routes — HTTP layer.

Thin routes that wire the core engine + plugins to HTTP.
All business logic lives in core/ or plugins/.
"""

from fasthtml.common import *
from app.core import *
from app.plugins import *
from app.ui import *

# ---------------------------------------------------------------------------
# Public routes
# ---------------------------------------------------------------------------
def home_route(session):
    """Home page — all public stories."""
    stories = get_stories()
    # Only show public stories on home, or demo
    public = {k: v for k, v in stories.items() if v.get('public') or k == 'demo'}
    cards = []
    for sid, st in public.items():
        cards.append(story_card(st, film_thumb))
    if not cards:
        cards.append(Div(
            H2("StoryFrames"),
            P("Generative layout stories — author scenes, each one grows from a seed + algorithm.", cls="sub"),
            A("Try the demo →", href="/story/demo", cls="btn btn-accent"),
            style="padding:40px 0;",
        ))
    return page_shell("Stories",
        Div(
            Div(
                A(APP_NAME, href="/", cls="brand"),
                Div(
                    A("Login", href="/login", cls="btn"),
                    A("Sign up", href="/register", cls="btn btn-accent"),
                    style="display:flex;gap:8px;",
                ),
                cls="topbar",
            ),
            Div(
                H1("Stories are shapes."),
                P("Each scene grows from a seed + an algorithm. Chain them into a story, play it back like a filmstrip.", cls="sub"),
                *cards,
            ),
        )
    )

# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------
def login_get(session):
    """Show login form."""
    return page_shell("Log in",
        Div(
            Div(
                A("← Home", href="/", cls="btn"),
                Div(APP_NAME, cls="brand"),
                A("Sign up", href="/register", cls="btn btn-accent"),
                cls="topbar",
            ),
            login_form(),
        )
    )

def login_post(session, email: str, password: str):
    """Process login."""
    user = login_user(session, email, password)
    if not user:
        return Response(status_code=401, headers={"HX-Redirect": "/login?error=1"})
    return Response(status_code=200, headers={"HX-Redirect": "/dashboard"})

def register_get(session):
    """Show registration form."""
    return page_shell("Sign up",
        Div(
            Div(
                A("← Home", href="/", cls="btn"),
                Div(APP_NAME, cls="brand"),
                A("Login", href="/login", cls="btn"),
                cls="topbar",
            ),
            register_form(),
        )
    )

def register_post(session, email: str, password: str):
    """Process registration."""
    try:
        user = register_user(session, email, password)
        return Response(status_code=200, headers={"HX-Redirect": "/dashboard"})
    except ValueError as e:
        return Response(status_code=400, headers={"HX-Redirect": "/register?error=1"})

def logout_route(session):
    """Log out."""
    logout_user(session)
    return Response(status_code=303, headers={"Location": "/"})

# ---------------------------------------------------------------------------
# Dashboard (logged-in home)
# ---------------------------------------------------------------------------
def dashboard_route(session):
    """User dashboard — their stories."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user  # Redirect response
    stories = get_stories()
    mine = {k: v for k, v in stories.items() if v.get('user_id') == user['id']}
    cards = []
    for sid, st in mine.items():
        cards.append(story_card(st, film_thumb))
    return page_shell("Dashboard",
        Div(
            Div(
                A(APP_NAME, href="/", cls="brand"),
                Div(
                    Span(user['email'], style="font-family:monospace;font-size:12px;color:var(--text-muted);"),
                    A("Logout", href="/logout", cls="btn"),
                    style="display:flex;gap:12px;align-items:center;",
                ),
                cls="topbar",
            ),
            Div(
                H1("Your stories"),
                P(f"{len(mine)} stories · {plan_limits(user)['price']} plan", cls="sub"),
                A("+ New story", href="/new", cls="btn btn-accent", style="margin-bottom:24px;"),
                *(cards if cards else [empty_stories_state()]),
            ),
        )
    )

# ---------------------------------------------------------------------------
# Story routes
# ---------------------------------------------------------------------------
def story_player_route(session, sid: str):
    """Play a story — filmstrip view."""
    st = get_story(sid)
    if not st:
        return page_shell("Not found", Div(H1("No such story."), cls="wrap"))
    # Check access: public, demo, or owner
    user = get_current_user(session)
    if not st.get('public') and st.get('id') != 'demo' and st.get('user_id') != (user.get('id') if user else None):
        return page_shell("Private", Div(H1("This story is private."), cls="wrap"))
    return page_shell(st['title'],
        Div(
            Div(
                A("← All stories", href="/" if not user else "/dashboard", cls="btn"),
                Div(APP_NAME, cls="brand"),
                A("Edit →", href=f"/story/{sid}/edit", cls="btn btn-accent") if (user and st.get('user_id') == user.get('id')) else Span(cls="btn", style="visibility:hidden;"),
                cls="topbar",
            ),
            Div(
                H1(st['title']),
                P(f"{len(st['scenes'])} scenes · by {st['author']}", cls="sub"),
                Div(
                    Div(
                        render_scene(st['scenes'][0]) if st['scenes'] else Div("No scenes yet.", cls="sub"),
                        id="stage", cls="stage-wrap",
                    ),
                    Div(
                        Div(
                            Button("◀ Prev", cls="btn", hx_get=f"/story/{sid}/scene/0", hx_target="#stage"),
                            Div("1 / " + str(len(st['scenes'])), id="count", cls="count"),
                            Button("Next ▶", cls="btn", hx_get=f"/story/{sid}/scene/0", hx_target="#stage"),
                            cls="controls",
                        ),
                        cls="player",
                    ),
                ),
                Div(
                    *[film_thumb(s, i, sid, active=(i == 0)) for i, s in enumerate(st['scenes'])],
                    cls="film",
                ),
            ),
        )
    )

def scene_partial_route(session, sid: str, idx: int):
    """HTMX partial — swap scene in player."""
    st = get_story(sid)
    if not st or not (0 <= idx < len(st['scenes'])):
        return Div("—", cls="sub")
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
# Editor routes
# ---------------------------------------------------------------------------
def new_story_form_route(session):
    """Show new story form."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user  # Redirect response
    return page_shell("New story",
        Div(
            Div(
                A("← Dashboard", href="/dashboard", cls="btn"),
                Div(APP_NAME, cls="brand"),
                Span(cls="btn", style="visibility:hidden;"),
                cls="topbar",
            ),
            Div(
                H1("Start a new story."),
                P("Give it a title. Scenes come next.", cls="sub"),
                Form(
                    _row(
                        Label("Title", Input(name="title", required=True, placeholder="e.g. The Shape of Water")),
                        Label("Author", Input(name="author", value=user['email'])),
                    ),
                    Button("Create story →", cls="btn btn-accent", style="margin-top:16px;"),
                    hx_post="/api/story", hx_swap="none",
                ),
            ),
        )
    )

def api_new_story_route(session, title: str, author: str = "anonymous"):
    """Create a new story."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user  # Redirect response
    # Check plan limits
    count = story_count(user['id'])
    allowed, msg = can_create_story(user, count)
    if not allowed:
        return Response(status_code=403, headers={"HX-Trigger": f"alert('{msg}')"})
    import random
    sid = str(random.randint(10_000_000, 99_999_999))
    create_story(sid, title, author, user['id'])
    return Response(status_code=200, headers={"HX-Location": f"/story/{sid}/edit"})

def story_editor_route(session, sid: str):
    """Edit a story — add scenes."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user  # Redirect response
    st = get_story(sid)
    if not st:
        return page_shell("Not found", Div(H1("No such story."), cls="wrap"))
    if st.get('user_id') != user.get('id'):
        return page_shell("Forbidden", Div(H1("Not your story."), cls="wrap"))
    return page_shell(f"Edit — {st['title']}",
        Div(
            Div(
                A("← Player", href=f"/story/{sid}", cls="btn"),
                Div(APP_NAME, cls="brand"),
                A("Open player →", href=f"/story/{sid}", cls="btn btn-accent"),
                cls="topbar",
            ),
            Div(
                H1(st['title']),
                P("Add a scene. Tweak the seed, swap the algorithm, rewrite the blocks.", cls="sub"),
                Div(
                    # New scene form
                    Div(
                        H3("New scene", style="margin-bottom:12px;"),
                        editor_form(sid),
                        style="flex:1;min-width:0;",
                    ),
                    # Scene list
                    Div(
                        H3("Scenes", style="margin-bottom:12px;"),
                        Div(
                            *[Div(
                                Div(render_scene(s), style="transform:scale(0.55);transform-origin:top left;"),
                                Div(f"seed {s['seed']} · {s['algorithm']} · {s['palette']}",
                                    style="font-family:monospace;font-size:11px;color:var(--text-muted);padding:6px 0 24px;"),
                            ) for s in st['scenes']],
                            id="scenelist",
                        ),
                        style="flex:1;min-width:0;",
                    ),
                    cls="grid2",
                ),
            ),
        )
    )

def api_add_scene_route(session, sid: str, seed: int, algorithm: str, palette: str,
                         caption: str = "", bt: list[str] = [], bx: list[str] = []):
    """Add a scene to a story."""
    user = require_user(session)
    if not isinstance(user, dict):
        return user  # Redirect response
    st = get_story(sid)
    if not st or st.get('user_id') != user.get('id'):
        return Div("Forbidden")
    # Check plan limits
    allowed, msg = can_add_scene(user, len(st['scenes']))
    if not allowed:
        return Div(msg, style="color:#E8436A;padding:12px;")
    blocks = [{"type": t, "text": x} for t, x in zip(bt or [], bx or [])]
    if not blocks:
        blocks = [make_block("heading", "New scene"), make_block("label", f"seed {seed} · {algorithm}")]
    scene = make_scene(algorithm, seed, palette, caption, blocks)
    add_scene(sid, scene)
    return Div(
        Div(render_scene(scene), style="transform:scale(0.55);transform-origin:top left;"),
        Div(f"seed {scene['seed']} · {scene['algorithm']} · {scene['palette']}",
            style="font-family:monospace;font-size:11px;color:var(--text-muted);padding:6px 0 24px;"),
    )

# ---------------------------------------------------------------------------
# Upgrade route
# ---------------------------------------------------------------------------
def upgrade_route(session):
    """Show upgrade/pricing page."""
    return page_shell("Pricing", upgrade_page())

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _row(*kids):
    return Div(*kids, style="display:flex;gap:12px;flex-wrap:wrap;margin-top:12px;")

def editor_form(sid):
    """Render the new scene editor form."""
    pal_opts = "\n".join(f'<option value="{n}">{n}</option>' for n, *_ in PALETTES)
    algo_opts = "\n".join(f'<option value="{a}">{a}</option>' for a in ALGORITHMS)
    return Form(
        _row(
            Label("Seed", Input(name="seed", type="number", value=str(random.randint(100, 999)))),
            Label("Algorithm", Select(NotStr(algo_opts), name="algorithm")),
            Label("Palette", Select(NotStr(pal_opts), name="palette")),
            Label("Caption", Input(name="caption", placeholder="Scene caption")),
        ),
        Div(
            Table(
                Thead(Tr(Th("type", style="text-align:left"), Th("text", style="text-align:left"))),
                Tbody(
                    Tr(Td(Input(value="heading", name="bt", style="width:90px;")),
                       Td(Textarea("Title here", name="bx", style="min-height:48px;"))),
                    Tr(Td(Input(value="body", name="bt", style="width:90px;")),
                       Td(Textarea("Body copy.", name="bx", style="min-height:48px;"))),
                    Tr(Td(Input(value="label", name="bt", style="width:90px;")),
                       Td(Textarea("seed · algo", name="bx", style="min-height:48px;"))),
                ),
                style="margin:14px 0;width:100%;",
            ),
            style="overflow:hidden;",
        ),
        Button("Add scene →", cls="btn btn-accent", style="margin-top:8px;"),
        hx_post=f"/api/story/{sid}/scene", hx_target="#scenelist", hx_swap="afterbegin",
    )
