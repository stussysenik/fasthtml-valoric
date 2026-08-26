"""
StoryFrames Plugins — feature extensions for the microkernel.

Each plugin is independent and can be added/removed without touching the core.
"""

from .db import (
    get_db, init_db,
    get_stories, get_story, get_scenes,
    create_story, add_scene, delete_story, set_public,
    story_count,
)
from .auth import (
    get_current_user, login_user, register_user, logout_user, require_user,
    auth_nav, login_form, register_form,
)
from .billing import (
    PLANS, plan_limits, is_pro, require_pro, activate_pro,
    can_create_story, can_add_scene,
    upgrade_prompt, upgrade_page,
)

__all__ = [
    # db
    "get_db", "init_db",
    "get_stories", "get_story", "get_scenes",
    "create_story", "add_scene", "delete_story", "set_public",
    "story_count",
    # auth
    "get_current_user", "login_user", "register_user", "logout_user", "require_user",
    "auth_nav", "login_form", "register_form",
    # billing
    "PLANS", "plan_limits", "is_pro", "require_pro", "activate_pro",
    "can_create_story", "can_add_scene",
    "upgrade_prompt", "upgrade_page",
]
