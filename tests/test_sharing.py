"""Sharing — owner toggles public, Pro-gated, non-owners refused."""
from fasthtml.common import Response
from fasthtml.core import to_xml
from app.plugins import (
    register_user, create_story, add_scene, set_public,
    require_pro, activate_pro,
)
from app.routes import api_story_public_route, story_player_route


def _story(session, sid="s1"):
    register_user(session, "owner@example.com", "long-password")
    user_id = session["user_id"]
    create_story(sid, "Test Story", "owner", user_id=user_id)
    add_scene(sid, {"algorithm": "golden", "seed": 42, "palette": "carbon",
                    "blocks": []})


def test_owner_toggles_then_anonymous_sees_scene(fresh_db):
    session = {}
    _story(session)
    activate_pro(session["user_id"])
    assert "This story is private." in str(story_player_route({}, "s1"))

    resp = api_story_public_route(session, "s1")
    assert type(resp).__name__ != "Response"
    html = to_xml(resp)
    assert ">Unshare<" in html and 'aria-checked="true"' in html
    assert 'role="switch"' in html
    assert "This story is private." not in str(story_player_route({}, "s1"))


def test_free_plan_refused_no_state_change(fresh_db):
    session = {}
    _story(session)

    resp = api_story_public_route(session, "s1")
    html = to_xml(resp)
    assert "Pro" in html

    from app.plugins import get_story
    assert not get_story("s1").get("public")


def test_non_owner_forbidden(fresh_db):
    owner = {}
    _story(owner)
    stranger = {}
    register_user(stranger, "stranger@example.com", "long-password")

    resp = api_story_public_route(stranger, "s1")
    assert resp.status_code == 403

    from app.plugins import get_story
    assert not get_story("s1").get("public")
