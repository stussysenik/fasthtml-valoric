"""
Billing plugin — tier enforcement and plan gates.

Two tiers:
- free:  3 stories, 10 scenes each, public sharing off
- pro:   unlimited stories, unlimited scenes, public sharing, export

Enforcement is done at the route level via the `require_pro` decorator
and the `plan_limit` helper.
"""

from functools import wraps
from fasthtml.common import *

# ---------------------------------------------------------------------------
# Plan configuration
# ---------------------------------------------------------------------------
PLANS = {
    "free": {
        "name": "free",
        "max_stories": 3,
        "max_scenes_per_story": 10,
        "public_sharing": False,
        "export": False,
        "price": "$0",
    },
    "pro": {
        "name": "pro",
        "max_stories": None,   # unlimited
        "max_scenes_per_story": None,  # unlimited
        "public_sharing": True,
        "export": True,
        "price": "$12/mo",
    },
}

def activate_pro(user_id):
    """Set a user's plan to pro."""
    from .db import get_db
    db = get_db()
    db.execute("UPDATE users SET plan='pro' WHERE id=?", (user_id,))
    db.commit()

def plan_limits(user):
    """Get plan limits for a user."""
    plan = user.get('plan', 'free') if user else 'free'
    return PLANS.get(plan, PLANS['free'])

def is_pro(user):
    """Check if user has pro plan."""
    return user and user.get('plan') == 'pro'

def require_pro(user):
    """Check if user can access pro features. Returns (allowed, message)."""
    limits = plan_limits(user)
    if limits['price'] == '$0':
        return False, "This is a Pro feature. Upgrade to unlock."
    return True, ""

def can_create_story(user, current_count):
    """Check if user can create another story."""
    limits = plan_limits(user)
    max_stories = limits['max_stories']
    if max_stories is None:
        return True, ""
    if current_count >= max_stories:
        return False, f"Free plan limited to {max_stories} stories. Upgrade to Pro for unlimited."
    return True, ""

def can_add_scene(user, scene_count):
    """Check if user can add another scene."""
    limits = plan_limits(user)
    max_scenes = limits['max_scenes_per_story']
    if max_scenes is None:
        return True, ""
    if scene_count >= max_scenes:
        return False, f"Free plan limited to {max_scenes} scenes per story. Upgrade to Pro for unlimited."
    return True, ""

# ---------------------------------------------------------------------------
# Upgrade prompt UI
# ---------------------------------------------------------------------------
def upgrade_prompt(feature="this feature"):
    """Render an upgrade prompt card."""
    return Div(
        Div("🔒", style="font-size:32px;margin-bottom:8px;"),
        H2("Upgrade to Pro"),
        P(f"{feature} requires a Pro plan.", cls="sub"),
        P("Unlimited stories, unlimited scenes, public sharing, export — $12/mo.",
          style="font-size:13px;color:#8a8a93;margin-bottom:20px;"),
        A("Upgrade →", href="/upgrade", cls="btn btn-accent"),
        style="text-align:center;padding:48px 24px;border:1px solid #2a2a2e;border-radius:12px;max-width:420px;margin:60px auto;",
    )

def upgrade_page():
    """Render the full upgrade/pricing page."""
    return Div(
        Div(
            A("← Back", href="/dashboard", cls="btn"),
            Div("StoryFrames", cls="brand"),
            Span(cls="btn", style="visibility:hidden;"),
            cls="topbar",
        ),
        Div(
            H1("Simple pricing"),
            P("Start free. Upgrade when you need more.", cls="sub"),
            Div(
                # Free plan card
                Div(
                    H3("Free"),
                    Div("$0", style="font-size:36px;font-weight:600;margin:12px 0;"),
                    P("For trying things out"),
                    Ul(
                        Li("3 stories"),
                        Li("10 scenes per story"),
                        Li("All layout algorithms"),
                        Li("No public sharing"),
                        style="list-style:none;padding:0;margin:16px 0;font-size:13px;color:#8a8a93;",
                    ),
                    A("Current plan", href="/dashboard", cls="btn", style="width:100%;text-align:center;cursor:default;opacity:0.5;"),
                    style="flex:1;padding:24px;border:1px solid #2a2a2e;border-radius:12px;",
                ),
                # Pro plan card
                Div(
                    H3("Pro"),
                    Div("$12/mo", style="font-size:36px;font-weight:600;margin:12px 0;"),
                    P("For serious storytellers"),
                    Ul(
                        Li("Unlimited stories"),
                        Li("Unlimited scenes"),
                        Li("All layout algorithms"),
                        Li("Public sharing links"),
                        Li("Export to HTML/PNG"),
                        style="list-style:none;padding:0;margin:16px 0;font-size:13px;color:#8a8a93;",
                    ),
                    A("Upgrade to Pro →", href="#", cls="btn btn-accent", style="width:100%;text-align:center;",
                      hx_post="/api/upgrade", hx_swap="none"),
                    style="flex:1;padding:24px;border:2px solid #FF5A1F;border-radius:12px;background:#0e0f12;",
                ),
                style="display:flex;gap:20px;margin-top:32px;",
            ),
            cls="wrap",
        ),
    )
