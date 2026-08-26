"""
White-label component roles (L4) — headless contracts, server-rendered.

Each function adopts an Ark UI interaction contract onto a plain server-rendered
element. No JS component library; HTMX + native elements carry the behavior.
Contracts per openspec/changes/generate-v2/design.md:

    dialog  <dialog class="sheet">   Esc closes, focus returns, aria-modal
    slider  <input type="range">     arrow keys step, aria-valuetext
    switch  <button role="switch">   Space/Enter flip, announced state
    toast   <div role="alert">       announced on insertion

dialog and slider are adopted when matching UI exists; today only switch
and toast have living call sites.
"""

from fasthtml.common import Button, Div


def switch(label, checked=False, hx_post=None, target=None, id=None):
    """Binary command — one word, announced state, keyboard-flippable."""
    return Button(
        label,
        role="switch",
        aria_checked=str(bool(checked)).lower(),
        cls="btn",
        hx_post=hx_post,
        hx_swap="outerHTML",
        hx_target=target or "this",
        id=id or None,
    )


def toast(message):
    """Transient status announced on insertion via role=alert."""
    return Div(message, cls="error-msg", role="alert")
