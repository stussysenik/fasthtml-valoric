"""Upgrade flow — POST /api/upgrade activates pro, requires a session."""
import pytest
from app.plugins import db as dbm
from app.plugins import register_user, get_current_user, plan_limits
from app.routes import api_upgrade_route


@pytest.fixture()
def fresh_db(tmp_path):
    dbm._db = None
    dbm._db_path = str(tmp_path / "upgrade.db")
    yield
    if dbm._db is not None:
        dbm._db.close()
    dbm._db = None


def test_anonymous_redirects_to_login(fresh_db):
    resp = api_upgrade_route({})
    assert type(resp).__name__ == "Redirect"
    assert resp.loc == "/login"


def test_free_user_upgrades_to_pro(fresh_db):
    session = {}
    register_user(session, "pro@example.com", "long-password")
    user = get_current_user(session)
    assert plan_limits(user)["name"] == "free"

    resp = api_upgrade_route(session)
    assert resp.loc == "/dashboard"

    upgraded = get_current_user(session)
    assert plan_limits(upgraded)["name"] == "pro"
