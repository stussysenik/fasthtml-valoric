# StoryFrames Renderer — turns engine output into FastHTML components.
# Depends only on fasthtml.common and the core engine.
# No auth, no DB, no app state — pure rendering functions.

from fasthtml.common import *
from .engine import layout, palette, W, H

# ---------------------------------------------------------------------------
# Block rendering — each cell becomes a positioned <div>, type decides the mark
# ---------------------------------------------------------------------------
def render_block(cell, pal):
    # Render a single layout cell as a positioned FastHTML component.
    b, accent, ink = cell["block"], pal["accent"], pal["ink"]
    s = b.get("text", "")
    t = b.get("type", "heading")

    if t == "heading":
        inner = Div(s, style=f"font-size:46px;color:{ink};line-height:1.05;letter-spacing:-0.01em;")
    elif t == "small":
        inner = Div(s.upper(), style=f"font-size:13px;letter-spacing:0.18em;color:{ink};opacity:0.85;")
    elif t == "body":
        inner = Div(s, style=f"font-size:15px;color:{ink};opacity:0.82;line-height:1.5;max-width:52ch;")
    elif t == "quote":
        parts = s.split("::")
        text, cite = parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""
        inner = Div(
            Div("\u201c", style=f"font-size:56px;color:{accent};line-height:0.9;"),
            Div(text, style=f"font-size:28px;color:{ink};line-height:1.25;margin-top:6px;"),
            *( [Div(f"— {cite}", style=f"margin-top:10px;color:{accent};font-size:13px;")] if cite else [] ),
        )
    elif t == "label":
        inner = Div(s.upper(), style=f"font-size:10px;letter-spacing:0.2em;color:{accent};font-family:monospace;")
    elif t == "stat":
        parts = s.split("::")
        num, lbl = parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""
        inner = Div(
            Div(num, style=f"font-size:58px;color:{accent};line-height:1;"),
            *( [Div(lbl, style=f"font-size:12px;color:{ink};opacity:0.7;margin-top:6px;")] if lbl else [] ),
        )
    elif t == "image":
        inner = Div("▢", style=f"font-size:40px;color:{accent};opacity:0.5;display:flex;align-items:center;justify-content:center;")
    else:
        inner = Div(s, style=f"font-size:40px;color:{ink};")

    return Div(inner, style=(
        f"position:absolute;left:{cell['x']}px;top:{cell['y']}px;"
        f"width:{cell['w']}px;height:{cell['h']}px;padding:24px;"
        f"box-sizing:border-box;overflow:hidden;"
    ))

def render_scene(scene):
    # Render a full scene: positioned cells + caption.
    pal = palette(scene["palette"])
    cells = layout(scene["algorithm"], scene["blocks"], scene["seed"])
    canvas = Div(
        *[render_block(c, pal) for c in cells],
        style=(f"position:relative;width:{W}px;height:{H}px;background:{pal['bg']};"
               f"border-radius:14px;overflow:hidden;"),
    )
    caption = Div(
        scene.get("caption", ""),
        style=f"margin-top:14px;color:{pal['ink']};opacity:0.6;font-size:13px;font-family:monospace;",
    )
    return Div(canvas, caption)

def render_thumbnail(scene, width=200):
    # Render a small filmstrip thumbnail of a scene.
    pal = palette(scene["palette"])
    cells = layout(scene["algorithm"], scene["blocks"], scene["seed"])
    scale = width / W
    thumb_h = round(H * scale)
    return Div(
        *[Div(style=(
            f"position:absolute;left:{c['x']*scale}px;top:{c['y']*scale}px;"
            f"width:{c['w']*scale}px;height:{c['h']*scale}px;"
            f"background:{pal['accent']}{'22' if c['block']['type'] in ('body','label','small') else 'b0'};"
            f"outline:1px solid {pal['bg']};"
        )) for c in cells[:6]],
        style=f"position:relative;width:{width}px;height:{thumb_h}px;background:{pal['bg']};",
    )
