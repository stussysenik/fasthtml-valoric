"""White-label roles — ARIA contracts on server-rendered elements."""
from fasthtml.core import to_xml
from app.ui.roles import switch, toast


def test_switch_contract():
    html = to_xml(switch("Share", checked=False, id="x"))
    assert 'role="switch"' in html
    assert 'aria-checked="false"' in html
    assert "<button" in html


def test_switch_label_single_command():
    for state in (False, True):
        label = "Share" if not state else "Unshare"
        html = to_xml(switch(label, checked=state))
        assert f">{label}</button>" in html
        words = label.split()
        assert len(words) == 1


def test_toast_contract():
    html = to_xml(toast("Invalid email"))
    assert 'role="alert"' in html
    assert "error-msg" in html


def test_share_control_delta_is_aria_only():
    """Pre-roles markup vs post-roles: only the accessibility attrs differ."""
    import re
    from fasthtml.common import Button
    from app.routes import _share_control


    strip_aria = lambda s: re.sub(r'\s(role|aria-[a-z]+)="[^"]*"', "", s)
    before = strip_aria(to_xml(Button("Unshare", cls="btn", id="sharectl",
                                      hx_post="/api/story/s1/public",
                                      hx_swap="outerHTML", hx_target="this")))
    after = strip_aria(to_xml(_share_control("s1", True)))
    assert before == after
