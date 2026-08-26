"""Player transport — correct targets on first paint, keyboard mirror."""
from app.plugins import create_story, add_scene
from app.routes import story_player_route


def _story(sid="s1", n=4):
    create_story(sid, "Player", "StoryFrames")
    for i in range(n):
        add_scene(sid, {"algorithm": "golden", "seed": 100 + i, "palette": "carbon",
                        "blocks": [{"type": "heading", "text": f"S{i}"}]})


def test_initial_controls_wrap(fresh_db):
    _story()
    html = str(story_player_route({}, "s1"))
    assert "/story/s1/scene/3" in html   # Prev wraps to last
    assert "/story/s1/scene/1" in html   # Next advances


def test_keyboard_script_once(fresh_db):
    _story()
    html = str(story_player_route({}, "s1"))
    assert html.count("ArrowRight") == 1
    assert "ArrowLeft" in html


def test_single_scene_no_crash(fresh_db):
    _story(n=1)
    html = str(story_player_route({}, "s1"))
    assert "1 / 1" in html
