"""Test the microkernel core engine."""
import pytest
from app.core import *

def test_layout_golden():
    """Golden algorithm produces cells."""
    blocks = [make_block("heading", "Test"), make_block("body", "Body")]
    cells = layout("golden", blocks, 101)
    assert len(cells) > 0
    assert all("x" in c and "y" in c and "w" in c and "h" in c for c in cells)

def test_layout_grid():
    """Grid algorithm produces cells."""
    blocks = [make_block("heading", "Test"), make_block("body", "Body")]
    cells = layout("grid", blocks, 202)
    assert len(cells) > 0

def test_layout_radial():
    """Radial algorithm produces cells."""
    blocks = [make_block("heading", "Test"), make_block("body", "Body")]
    cells = layout("radial", blocks, 303)
    assert len(cells) > 0

def test_layout_deterministic():
    """Same seed produces same layout."""
    blocks = [make_block("heading", "Test"), make_block("body", "Body")]
    a = layout("golden", blocks, 42)
    b = layout("golden", blocks, 42)
    assert a == b

def test_palette():
    """Palette lookup works."""
    pal = palette("ocean")
    assert pal["accent"] == "#4D8AFF"
    assert pal["bg"] == "#06122B"

def test_palette_fallback():
    """Unknown palette falls back to carbon."""
    pal = palette("nonexistent")
    assert pal["accent"] == "#FF5A1F"

def test_demo_stories():
    """Demo stories have correct structure."""
    demos = demo_stories()
    assert "demo" in demos
    assert len(demos["demo"]["scenes"]) == 4

def test_render_scene():
    """Scene renders without error."""
    scene = make_scene("golden", 101, "carbon", "Test", [
        make_block("heading", "Hello"),
        make_block("body", "World"),
    ])
    html = render_scene(scene)
    assert html is not None

def test_render_thumbnail():
    """Thumbnail renders without error."""
    scene = make_scene("grid", 202, "ocean", "", [make_block("heading", "Test")])
    html = render_thumbnail(scene)
    assert html is not None

def test_canvas_dimensions():
    """Cells stay within canvas bounds."""
    blocks = [make_block("heading", "Test")]
    for algo in ALGORITHMS:
        cells = layout(algo, blocks, 100)
        for c in cells:
            assert c["x"] >= 0
            assert c["y"] >= 0
            assert c["x"] + c["w"] <= W + 1  # rounding
            assert c["y"] + c["h"] <= H + 1
