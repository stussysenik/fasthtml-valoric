"""
StoryFrames UI — MonsterUI-based design system.

Provides consistent, professional UI components across the app.
Uses MonsterUI (FrankenUI + Tailwind + DaisyUI) for polished rendering.
"""

from fasthtml.common import *
from monsterui.all import *

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
APP_NAME = "StoryFrames"

def theme_colors():
    """Return CSS custom properties for theming."""
    return """
    :root {
        --accent: #FF5A1F;
        --accent-hover: #E54D16;
        --bg: #0a0a0b;
        --surface: #141416;
        --surface-2: #1d1d21;
        --border: #2a2a2e;
        --text: #ededed;
        --text-muted: #8a8a93;
    }
    """

def base_css():
    """Global stylesheet — dark, editorial, monospace accents."""
    return """
    body {
        font-family: system-ui, -apple-system, sans-serif;
        background: var(--bg);
        color: var(--text);
        margin: 0;
    }
    .wrap { max-width: 1100px; margin: 0 auto; padding: 32px 24px; }
    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        margin-bottom: 28px; gap: 12px;
    }
    .brand {
        font-family: monospace; font-size: 13px; letter-spacing: 0.22em;
        text-transform: uppercase; opacity: 0.9;
    }
    .btn {
        display: inline-block; padding: 9px 16px;
        border: 1px solid var(--border); border-radius: 8px;
        color: var(--text); text-decoration: none; font-size: 13px;
        font-family: monospace; transition: all .15s;
        background: transparent; cursor: pointer;
    }
    .btn:hover { border-color: #555; transform: translateY(-1px); }
    .btn-accent { background: var(--accent); border-color: var(--accent); color: #fff; }
    .btn-accent:hover { background: var(--accent-hover); border-color: var(--accent-hover); }
    h1 { font-weight: 400; font-size: 46px; line-height: 1.06; margin: 0 0 6px; letter-spacing: -0.01em; }
    h2 { font-weight: 400; font-size: 28px; line-height: 1.1; margin: 0; }
    h3 { font-weight: 400; font-size: 18px; margin: 0; }
    .sub { color: var(--text-muted); font-size: 14px; font-family: monospace; margin-bottom: 32px; }
    .film {
        display: flex; gap: 14px; overflow-x: auto;
        padding: 12px 0 24px; scroll-snap-type: x mandatory;
    }
    .thumb {
        scroll-snap-align: start; flex: 0 0 auto; width: 200px;
        border-radius: 10px; overflow: hidden; border: 1px solid var(--surface-2);
        transition: transform .15s; position: relative;
        text-decoration: none; color: inherit; display: block;
    }
    .thumb:hover { transform: translateY(-3px); border-color: #333; }
    .thumb canvas { width: 100%; display: block; }
    .thumb .meta { padding: 8px 10px; font-size: 11px; font-family: monospace; color: var(--text-muted); background: var(--surface); }
    .thumb .num { color: var(--text); }
    .player { position: relative; }
    .controls { display: flex; gap: 10px; align-items: center; margin-top: 18px; }
    .count { font-family: monospace; font-size: 13px; color: var(--text-muted); min-width: 56px; text-align: center; }
    .stage-wrap { display: flex; justify-content: center; }
    .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
    @media(max-width: 820px) { .grid2 { grid-template-columns: 1fr; } h1 { font-size: 34px; } }
    .card {
        border: 1px solid var(--border); border-radius: 12px;
        padding: 24px; background: var(--surface);
    }
    .empty-state {
        text-align: center; padding: 60px 24px;
        border: 1px dashed var(--border); border-radius: 12px;
        color: var(--text-muted);
    }
    """

# ---------------------------------------------------------------------------
# Page shell
# ---------------------------------------------------------------------------
def page_shell(title, *content):
    """Wrap content in a full HTML page with HTMX + styles."""
    return (
        Title(f"{title} — {APP_NAME}"),
        Script(src="https://unpkg.com/htmx.org@2.0.4"),
        Style(theme_colors() + base_css()),
        *content,
    )

def topbar(session, nav_fn=None):
    """Render the top navigation bar."""
    if nav_fn:
        return nav_fn(session)
    return Div(
        A(APP_NAME, href="/", cls="brand"),
        A("Login", href="/login", cls="btn"),
        cls="topbar",
    )

# ---------------------------------------------------------------------------
# UI building blocks
# ---------------------------------------------------------------------------
def story_card(story, thumb_fn):
    # Render a story card with filmstrip of scenes.
    cards = []
    for i, scene in enumerate(story.get('scenes', [])):
        thumb = thumb_fn(scene, i, story['id'])
        cards.append(thumb)
    film = Div(*cards, cls="film") if cards else Div("No scenes yet.", cls="empty-state", style="margin-bottom:14px;")
    return Div(
        H2(story['title']),
        P(f"{len(story.get('scenes', []))} scenes · by {story.get('author', 'anonymous')}",
          cls="sub", style="margin-bottom:14px;"),
        film,
        A("Open player →", href=f"/story/{story['id']}", cls="btn btn-accent", style="margin-top:18px;"),
    )

def empty_stories_state():
    # Render the empty state for no stories.
    icon = Div("📭", style="font-size:48px;margin-bottom:12px;")
    heading = H2("No stories yet")
    sub = P("Create your first story to get started.", cls="sub")
    btn = A("Create story →", href="/new", cls="btn btn-accent", style="margin-top:16px;")
    return Div(icon, heading, sub, btn, cls="empty-state", style="margin-top:40px;")

def film_thumb(scene, idx, sid, active=False):
    """Render a filmstrip thumbnail linking to a scene."""
    from app.core import render_thumbnail, palette
    pal = palette(scene["palette"])
    thumb = render_thumbnail(scene)
    first = scene["blocks"][0].get("text", "") if scene.get("blocks") else ""
    return A(
        thumb,
        Div(
            Div(f"{idx+1}. {first[:20]}…" if first else f"Scene {idx+1}"),
            Div(f"seed {scene['seed']} · {scene['algorithm']}", style="color:#555;font-size:10px;"),
            cls="meta",
        ),
        cls="thumb",
        hx_get=f"/story/{sid}/scene/{idx}",
        hx_target="#stage",
        hx_swap="innerHTML",
        style=("outline:2px solid var(--accent);outline-offset:2px;" if active else ""),
    )
