"""
StoryFrames — microkernel app package.

App factory lives here. Root app.py re-exports for Procfile compatibility.
"""

import random
from fasthtml.common import *
from app.core import demo_stories
from app.plugins import init_db, get_stories, create_story
from app.routes import (
    home_route, login_get, login_post, register_get, register_post,
    logout_route, dashboard_route,
    story_player_route, scene_partial_route,
    new_story_form_route, api_new_story_route,
    story_editor_route, api_add_scene_route,
    upgrade_route,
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
def create_app():
    """Create and configure the FastHTML app."""
    seed_demo()
    app, rt = fast_app(pico=False)

    # ---- Public ----
    @rt("/")
    def home(session):
        return home_route(session)

    @rt("/story/{sid}")
    def story_player(session, sid: str):
        return story_player_route(session, sid)

    @rt("/story/{sid}/scene/{idx}")
    def scene_partial(session, sid: str, idx: int):
        return scene_partial_route(session, sid, idx)

    # ---- Auth ----
    @rt("/login")
    def login_get_route(session):
        return login_get(session)

    @rt("/login", methods=["POST"])
    def login_post_route(session, email: str, password: str):
        return login_post(session, email, password)

    @rt("/register")
    def register_get_route(session):
        return register_get(session)

    @rt("/register", methods=["POST"])
    def register_post_route(session, email: str, password: str):
        return register_post(session, email, password)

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
    @rt("/api/story", methods=["POST"])
    def api_new_story(session, title: str, author: str = "anonymous"):
        return api_new_story_route(session, title, author)

    @rt("/api/story/{sid}/scene", methods=["POST"])
    def api_add_scene(session, sid: str, seed: int, algorithm: str, palette: str,
                       caption: str = "", bt: list[str] = [], bx: list[str] = []):
        return api_add_scene_route(session, sid, seed, algorithm, palette, caption, bt, bx)

    # ---- Billing ----
    @rt("/upgrade")
    def upgrade(session):
        return upgrade_route(session)

    @rt("/pricing")
    def pricing(session):
        return upgrade_route(session)

    return app

# ---------------------------------------------------------------------------
# Default app instance (for `uvicorn app:app` and Procfile)
# ---------------------------------------------------------------------------
app = create_app()
