"""Editor generate fragment — params visible, badge only when degraded."""
from app.core.cerebras import _extract
from app.routes import _scene_added_fragment


def test_fallback_scene_renders_params_and_badge():
    scene, source = _extract("calm ocean at dusk", lambda msgs: None)
    assert source == "fallback"
    html = str(_scene_added_fragment("s1", scene, source))
    assert f"seed {scene['seed']} · {scene['algorithm']} · {scene['palette']}" in html
    assert "fallback" in html
    assert "model" not in html.split("t-mono")[0]


def test_model_source_has_no_badge():
    scene = {"algorithm": "golden", "seed": 500, "palette": "ocean",
             "caption": "", "blocks": [{"type": "heading", "text": "Hi"}]}
    html = str(_scene_added_fragment("s1", scene, "model"))
    assert 'id="gen-source"' not in html
    assert "seed 500 · golden · ocean" in html


def test_manual_scene_has_no_badge():
    scene = {"algorithm": "grid", "seed": 700, "palette": "moss",
             "caption": "", "blocks": [{"type": "body", "text": "x"}]}
    html = str(_scene_added_fragment("s1", scene))
    assert 'id="gen-source"' not in html
    assert "grid" in html
