"""Deletion — owner deletes, demo protected, strangers refused."""
from app.plugins import register_user, create_story, add_scene, get_story
from app.routes import api_story_delete_route
from app.core import DEMO_ID


def _story(session, sid="s1"):
    register_user(session, "owner@example.com", "long-password")
    create_story(sid, "Mine", "owner", user_id=session["user_id"])
    add_scene(sid, {"algorithm": "golden", "seed": 42, "palette": "carbon",
                    "blocks": [{"type": "heading", "text": "Hi"}]})


def test_owner_deletes_own_story(fresh_db):
    session = {}
    _story(session)
    resp = api_story_delete_route(session, "s1")
    assert resp.status_code == 204
    assert get_story("s1") is None


def test_demo_protected(fresh_db):
    session = {}
    register_user(session, "owner@example.com", "long-password")
    create_story(DEMO_ID, "Origin", "StoryFrames")

    resp = api_story_delete_route(session, DEMO_ID)
    assert type(resp).__name__ != "Response"
    assert "Protected" in resp.children[0].children[0]
    assert get_story(DEMO_ID) is not None


def test_non_owner_forbidden(fresh_db):
    owner = {}
    _story(owner)
    stranger = {}
    register_user(stranger, "other@example.com", "long-password")

    resp = api_story_delete_route(stranger, "s1")
    assert resp.status_code == 403
    assert get_story("s1") is not None
