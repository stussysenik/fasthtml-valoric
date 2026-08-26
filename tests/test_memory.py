"""Retrieval — few-shot context appears with an index; degrades to zero without."""
from app.core import memory
from app.core.cerebras import _extract


def test_absent_dependency_yields_no_context(monkeypatch):
    monkeypatch.setattr(memory, "_FAISS", False)
    memory.wire([("calm sea", "radial", "ocean")] * 5)
    assert memory.context_for("calm ocean") == []
    msgs, source = _capture_prompt("calm ocean", lambda m: None)
    assert "Similar past scenes" not in msgs[0]["content"]
    assert source == "fallback"


def test_fake_index_surfaces_neighbor_lines(monkeypatch):
    rows = [("calm sea dusk", "radial", "ocean"),
            ("bold fire", "grid", "carbon"),
            ("quiet moss", "golden", "moss")]
    monkeypatch.setattr(memory, "_FAISS", True)
    monkeypatch.setattr(memory, "_ensure_index", lambda: (FakeSearch(), rows))

    lines = memory.context_for("calm ocean at dusk", k=3)
    assert len(lines) == 3
    assert lines[0] == "calm sea dusk · radial · ocean"

    msgs, _ = _capture_prompt("calm ocean", lambda m: None)
    assert "Similar past scenes" in msgs[0]["content"]


class FakeSearch:
    """Stands in for faiss.IndexFlatL2 — returns all rows, nearest first."""
    def add(self, v): pass
    def search(self, q, k):
        return ([list(range(k))], [list(range(k))])


def _capture_prompt(prompt, transport_reply):
    seen = {}
    def transport(msgs):
        if not seen:
            seen.update(msgs=msgs)
        return None
    _, source = _extract(prompt, transport)
    return seen["msgs"], source
