"""SceneIntent validation — the L2 boundary is closed."""
from app.core.intent import validate, SEED_MIN, SEED_MAX


def _valid():
    return {"algorithm": "golden", "palette": "carbon", "seed": 142,
            "caption": "ok", "blocks": [{"type": "heading", "text": "Hi"}]}


def test_valid_intent_passes():
    out = validate(_valid())
    assert isinstance(out, dict)
    assert out == _valid()


def test_unknown_algorithm_and_stray_key_named():
    raw = _valid() | {"algorithm": "hexagonal", "font": "inter"}
    v = validate(raw)
    assert any("algorithm" in x and "hexagonal" in x for x in v)
    assert any("font" in x for x in v)


def test_unknown_palette_named():
    v = validate(_valid() | {"palette": "neon"})
    assert any("palette" in x and "neon" in x for x in v)


def test_seven_blocks_refused():
    blocks = [{"type": "label", "text": str(i)} for i in range(7)]
    v = validate(_valid() | {"blocks": blocks})
    assert any("blocks" in x and "7" in x for x in v)


def test_string_seed_refused():
    v = validate(_valid() | {"seed": "42"})
    assert any("seed" in x and "not an integer" in x for x in v)


def test_missing_required_fields_named():
    v = validate({"caption": "x"})
    assert any(x.startswith("algorithm") for x in v)
    assert any(x.startswith("palette") for x in v)
    assert any(x.startswith("seed") for x in v)


def test_bad_block_type_and_empty_text_named():
    raw = _valid() | {"blocks": [{"type": "title", "text": "x"}, {"type": "body", "text": ""}]}
    v = validate(raw)
    assert any("blocks[0]" in x for x in v)
    assert any("blocks[1]" in x for x in v)


def test_non_dict_refused():
    assert isinstance(validate("golden"), list)


def test_seed_bounds():
    lo = validate(_valid() | {"seed": SEED_MIN})
    hi = validate(_valid() | {"seed": SEED_MAX})
    assert isinstance(lo, dict) and isinstance(hi, dict)
