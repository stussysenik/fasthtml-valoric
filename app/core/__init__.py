"""
StoryFrames Core — microkernel public API.

Import from here: from app.core import layout, render_scene, make_story, ...
"""

from .engine import (
    layout, palette, W, H,
    PALETTES, ALGORITHMS,
    make_block, make_scene, make_story,
    demo_stories, DEMO_ID,
)
from .renderer import render_scene, render_thumbnail, render_block
from .intent import validate

__all__ = [
    "layout", "palette", "W", "H",
    "PALETTES", "ALGORITHMS",
    "make_block", "make_scene", "make_story",
    "demo_stories", "DEMO_ID",
    "render_scene", "render_thumbnail", "render_block",
    "validate",
]
