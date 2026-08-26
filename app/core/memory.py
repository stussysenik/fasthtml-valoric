"""
Retrieval over seeded scenes — few-shot context for extraction (optional).

When faiss-cpu imports and a corpus is wired, `context_for(prompt)` returns
up to k neighbor lines ("caption · algorithm · palette") to anchor extraction.
Any other state — dependency absent, empty corpus, build failure — yields []
and the pipeline runs exactly as before. One log line at most, then silence.
"""

import math

try:
    import faiss
    import numpy as np
    _FAISS = True
except ImportError:
    _FAISS = False
    np = None

DIM = 64
_corpus = lambda: []          # wired at startup: [(caption, algorithm, palette), ...]
_state = {"index": None}


def wire(rows):
    """Install the scene corpus: iterable of (caption, algorithm, palette)."""
    global _corpus
    _corpus = lambda: rows


def available():
    return _FAISS


def context_for(prompt, k=3):
    """Up to k few-shot neighbor lines; [] when retrieval degrades off."""
    if not _FAISS:
        return []
    try:
        index, meta = _ensure_index()
        if index is None:
            return []
        q = _vec(prompt)
        _, ids = index.search([q] if np is None else np.stack([q]), min(k, len(meta)))
        return [f"{meta[i][0]} · {meta[i][1]} · {meta[i][2]}"
                for i in ids[0] if i < len(meta) and meta[i][0]]
    except Exception:
        return []


def _ensure_index():
    if _state["index"] is not None:
        return _state["index"]
    rows = [r for r in _corpus() if r[0]][:64]
    if len(rows) < 3:
        _state["index"] = (None, [])
        return _state["index"]
    index = faiss.IndexFlatL2(DIM)
    index.add(np.stack([_vec(r[0]) for r in rows]))
    _state["index"] = (index, rows)
    return _state["index"]


def _vec(text):
    """Deterministic bag-of-words projection — no external embedder needed."""
    v = [0.0] * DIM
    for tok in text.lower().split():
        h = _hash(tok)
        v[h % DIM] += 1.0
        v[(h // DIM) % DIM] += 0.5
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def _hash(tok):
    h = 5381
    for ch in tok:
        h = ((h << 5) + h + ord(ch)) & 0xFFFFFFFF
    return h
