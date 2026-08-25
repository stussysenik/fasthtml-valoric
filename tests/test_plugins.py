"""Test the database and auth plugins."""
import os, pytest
from app.plugins import *
from app.core import make_scene, make_block

@pytest.fixture(autouse=True)
def test_db(tmp_path):
    """Use a temp DB for each test."""
    import app.plugins.db as db_mod
    # Reset global state
    if db_mod._db:
        db_mod._db.close()
    db_mod._db = None
    db_mod._db_path = str(tmp_path / "test.db")
    yield
    if db_mod._db:
        db_mod._db.close()
    db_mod._db = None

def test_db_init():
    """Database initializes without error."""
    db = init_db(":memory:")
    assert db is not None

def test_create_and_get_story(test_db):
    """Create and retrieve a story."""
    init_db()
    create_story("test1", "Test Story", "tester", "user1")
    st = get_story("test1")
    assert st is not None
    assert st['title'] == "Test Story"
    assert st['author'] == "tester"

def test_add_scene(test_db):
    """Add a scene to a story."""
    init_db()
    create_story("test2", "Scene Test", "tester")
    scene = make_scene("golden", 101, "carbon", "Caption", [
        make_block("heading", "Hello"),
        make_block("body", "World"),
    ])
    add_scene("test2", scene)
    st = get_story("test2")
    assert len(st['scenes']) == 1
    assert st['scenes'][0]['algorithm'] == "golden"
    assert len(st['scenes'][0]['blocks']) == 2

def test_story_count(test_db):
    """Count stories for a user."""
    init_db()
    assert story_count("user1") == 0
    create_story("s1", "A", "a", "user1")
    create_story("s2", "B", "b", "user1")
    assert story_count("user1") == 2

def test_delete_story(test_db):
    """Delete a story removes it."""
    init_db()
    create_story("del1", "Delete me")
    assert get_story("del1") is not None
    delete_story("del1")
    assert get_story("del1") is None

def test_auth_register_and_login(test_db):
    """Register and log in a user."""
    class FakeSession(dict):
        def clear(self): super().clear()
    s = FakeSession()
    user = register_user(s, "test@example.com", "password123")
    assert user['email'] == "test@example.com"
    assert user['plan'] == "free"
    # Login
    s2 = FakeSession()
    logged_in = login_user(s2, "test@example.com", "password123")
    assert logged_in is not None
    assert logged_in['email'] == "test@example.com"

def test_auth_wrong_password(test_db):
    """Wrong password fails login."""
    class FakeSession(dict):
        def clear(self): super().clear()
    s = FakeSession()
    register_user(s, "test2@example.com", "password123")
    s2 = FakeSession()
    assert login_user(s2, "test2@example.com", "wrong") is None

def test_billing_limits():
    """Plan limits are enforced."""
    free_user = {'id': 'u1', 'plan': 'free'}
    pro_user = {'id': 'u2', 'plan': 'pro'}
    # Free: max 3 stories
    assert can_create_story(free_user, 0)[0] is True
    assert can_create_story(free_user, 3)[0] is False
    # Pro: unlimited
    assert can_create_story(pro_user, 100)[0] is True
    # Free: max 10 scenes
    assert can_add_scene(free_user, 0)[0] is True
    assert can_add_scene(free_user, 10)[0] is False
    # Pro: unlimited
    assert can_add_scene(pro_user, 100)[0] is True
