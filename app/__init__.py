"""
StoryFrames — microkernel app package.

App factory lives here. Root app.py re-exports for Procfile compatibility.
"""

import random
from fasthtml.common import *
from starlette.requests import Request
from app.core import demo_stories
from app.core import memory
from app.plugins import init_db, get_stories, get_scenes, create_story
from app.routes import (
    home_route, login_get, login_post, register_get, register_post,
    logout_route, dashboard_route,
    story_player_route, scene_partial_route,
    export_png_route, export_html_route,
    new_story_form_route, api_new_story_route,
    story_editor_route, api_add_scene_route,
    upgrade_route, api_upgrade_route, api_story_public_route,
    api_story_delete_route,
)
from app.routes.demo import (
    demo_page as _demo_page,
    demo_generate as _demo_generate,
    demo_select as _demo_select,
    demo_customize as _demo_customize,
    demo_share as _demo_share,
    demo_export_png as _demo_export_png,
    demo_export_html as _demo_export_html,
)

# ---------------------------------------------------------------------------
# Seed demo data on first run
# ---------------------------------------------------------------------------
def seed_demo():
    """Seed the demo story if DB is empty."""
    init_db()
    stories = get_stories()
    if 'demo' not in stories:
        demo = demo_stories()['demo']
        create_story(demo['id'], demo['title'], demo['author'])
        from app.plugins.db import add_scene
        for scene in demo['scenes']:
            add_scene('demo', scene)

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
def wire_memory():
    """Feed the retrieval corpus from stored scenes (no second store of truth)."""
    rows = []
    for sid in get_stories():
        for sc in get_scenes(sid):
            if sc.get('caption'):
                rows.append((sc['caption'], sc['algorithm'], sc['palette']))
    memory.wire(rows)


def create_app():
    """Create and configure the FastHTML app."""
    seed_demo()
    wire_memory()
    from starlette.requests import Request
    app, rt = fast_app(pico=False, canonical=False)

    # ---- Public ----
    @rt("/")
    def home(session):
        return home_route(session)

    @rt("/demo")
    def demo(session):
        return _demo_page(session)

    @rt("/demo/generate")
    def demo_generate(session, prompt: str = ""):
        return _demo_generate(session, prompt)

    @rt("/demo/select")
    def demo_select(session, seed: int = 0, algorithm: str = "", palette: str = "", source: str = ""):
        return _demo_select(session, seed, algorithm, palette, source)

    @rt("/demo/customize")
    def demo_customize(session, prompt: str = "", algorithm: str = "", palette: str = ""):
        return _demo_customize(session, prompt, algorithm, palette)

    @rt("/demo/share")
    def demo_share(session, prompt: str = ""):
        return _demo_share(session, prompt)

    @rt("/demo/export/png")
    def demo_export_png(session, seed: int = 0, algorithm: str = "", palette: str = ""):
        return _demo_export_png(session, seed, algorithm, palette)

    @rt("/demo/export/html")
    def demo_export_html(session, seed: int = 0, algorithm: str = "", palette: str = ""):
        return _demo_export_html(session, seed, algorithm, palette)

    @rt("/story/{sid}")
    def story_player(session, sid: str):
        return story_player_route(session, sid)

    @rt("/story/{sid}/scene/{idx}")
    def scene_partial(session, sid: str, idx: int):
        return scene_partial_route(session, sid, idx)

    @rt("/story/{sid}/scene/{idx}/export/png")
    def export_png(session, sid: str, idx: int):
        return export_png_route(session, sid, idx)

    @rt("/story/{sid}/scene/{idx}/export/html")
    def export_html(session, sid: str, idx: int):
        return export_html_route(session, sid, idx)

    # ---- Analytics (simple, no-JS) ----
    @rt("/api/analytics/summary")
    def api_analytics(session, req: Request):
        if req.method == "GET":
            from app.plugins import get_current_user
            user = get_current_user(session)
            if not user:
                return Response(status_code=403)
            from app.core.analytics import summary
            from starlette.responses import JSONResponse
            return JSONResponse(summary())
        return Response(status_code=405)

    # ---- Auth ----
    @rt("/login")
    def login_route(session, request: Request, email: str = None, password: str = None, error: str = None):
        if request.method == "POST" and email and password:
            return login_post(session, email, password)
        return login_get(session, error=error)

    @rt("/register")
    def register_route(session, request: Request, email: str = None, password: str = None, error: str = None):
        if request.method == "POST" and email and password:
            return register_post(session, email, password)
        return register_get(session, error=error)

    @rt("/logout")
    def logout(session):
        return logout_route(session)

    # ---- Dashboard ----
    @rt("/dashboard")
    def dashboard(session):
        return dashboard_route(session)

    # ---- Editor ----
    @rt("/new")
    def new_story_form(session):
        return new_story_form_route(session)

    @rt("/story/{sid}/edit")
    def story_editor(session, sid: str):
        return story_editor_route(session, sid)

    # ---- API ----
    @rt("/api/story")
    def api_new_story(session, request: Request, title: str = None, author: str = "anonymous"):
        if request.method == "POST" and title:
            return api_new_story_route(session, title, author)
        return Response(status_code=405)

    @rt("/api/story/{sid}", methods=["DELETE"])
    def api_story_delete(session, request: Request, sid: str):
        return api_story_delete_route(session, sid)

    @rt("/api/story/{sid}/scene")
    def api_add_scene(session, request: Request, sid: str, seed: int = None, algorithm: str = None,
                       palette: str = None, caption: str = "", ai_prompt: str = "",
                       bt: list[str] = [], bx: list[str] = []):
        if request.method == "POST":
            return api_add_scene_route(session, sid, seed, algorithm, palette, caption, ai_prompt, bt, bx)
        return Response(status_code=405)

    @rt("/api/story/{sid}/public")
    def api_story_public(session, request: Request, sid: str):
        if request.method == "POST":
            return api_story_public_route(session, sid)
        return Response(status_code=405)

    # ---- Billing ----
    @rt("/upgrade")
    def upgrade(session):
        return upgrade_route(session)

    @rt("/api/upgrade")
    def api_upgrade(session, request: Request):
        if request.method == "POST":
            return api_upgrade_route(session)
        return Response(status_code=405)

    @rt("/pricing")
    def pricing(session):
        return upgrade_route(session)

    return app

# ---------------------------------------------------------------------------
# Default app instance (for `uvicorn app:app` and Procfile)
# ---------------------------------------------------------------------------
app = create_app()
