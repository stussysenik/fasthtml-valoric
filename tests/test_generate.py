"""Extraction loop — validate before engine, one repair round, fallback."""
import json
from app.core.nim import _extract, generate_scene
from app.core.intent import validate


def _reply(**over):
    body = {"algorithm": "grid", "palette": "ocean", "seed": 500,
            "caption": "test", "blocks": [{"type": "heading", "text": "Hi"}]}
    body.update(over)
    return json.dumps(body)


def test_valid_model_reply_used_directly():
    scene, source = _extract("calm ocean", lambda msgs: _reply())
    assert source == "model"
    assert scene["algorithm"] == "grid" and isinstance(validate({
        "algorithm": scene["algorithm"], "palette": scene["palette"],
        "seed": scene["seed"], "caption": scene["caption"],
        "blocks": scene["blocks"]}), dict)


def test_hallucinated_param_triggers_repair():
    replies = [_reply(algorithm="hexagonal", font="inter"), _reply()]
    calls = []

    def transport(msgs):
        calls.append(msgs)
        return replies[len(calls) - 1]

    scene, source = _extract("p", transport)
    assert source == "repaired"
    assert len(calls) == 2
    assert "hexagonal" in calls[1][-1]["content"] and "font" in calls[1][-1]["content"]
    assert scene["algorithm"] == "grid"


def test_invalid_after_repair_falls_back():
    replies = [_reply(algorithm="hexagonal"), _reply(palette="neon")]
    calls = []

    def transport(msgs):
        calls.append(msgs)
        return replies[min(len(calls) - 1, 1)]

    scene, source = _extract("p", transport)
    assert source == "fallback"
    assert len(calls) == 2


def test_malformed_json_gets_repair_then_fallback_on_second_failure():
    replies = ["not json at all", "{{{"]
    calls = []

    def transport(msgs):
        calls.append(msgs)
        return replies[min(len(calls) - 1, 1)]

    scene, source = _extract("p", transport)
    assert source == "fallback"
    assert len(calls) == 2


def test_transport_down_falls_back_locally():
    scene, source = _extract("calm ocean at dusk", lambda msgs: None)
    assert source == "fallback"
    from app.core.intent import PALETTE_NAMES, ALGORITHMS
    assert scene["palette"] in PALETTE_NAMES and scene["algorithm"] in ALGORITHMS


def test_fallback_deterministic():
    a = generate_scene("calm ocean at dusk")
    b = generate_scene("calm ocean at dusk")
    assert a[1] == b[1] == "fallback"
    assert a[0]["seed"] == b[0]["seed"]
