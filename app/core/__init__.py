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
from .export import export_scene_png, export_scene_html
from .analytics import record_view, summary as analytics_summary

__all__ = [
    "layout", "palette", "W", "H",
    "PALETTES", "ALGORITHMS",
    "make_block", "make_scene", "make_story",
    "demo_stories", "DEMO_ID",
    "render_scene", "render_thumbnail", "render_block",
    "validate",
    "export_scene_png", "export_scene_html",
    "record_view", "analytics_summary",
]
