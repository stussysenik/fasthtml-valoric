# Tasks: generate-v2

Slices in dependency order; each lands green alone.

- [ ] 1. `app/core/intent.py` — `SceneIntent` schema + `validate(raw) ->
       Intent | Violations`. Pure, no network. Test: valid dict passes; unknown
       algorithm/palette key, 7 blocks, string seed each return named violations.
- [ ] 2. Rewire `cerebras.generate_scene` — request the schema as response
       format, validate via task 1, one repair round, then keyword fallback.
       Return `(intent, source)` where source ∈ {model, repaired, fallback}.
       Test (mocked transport): malformed JSON → repair call → fallback;
       never an unvalidated dict downstream.
- [ ] 3. Editor surface — fragment shows resolved params line
       (`seed · algorithm · palette`) already present; add source badge only
       when it differs from `model`. String law: value or noun, ≤2 words.
       Test: fallback scene renders with visible params.
- [ ] 4. Retrieval module `app/core/memory.py` — build faiss index from SQLite
       scenes when importable; k=3 neighbors into the extraction prompt;
       silent skip otherwise. Test with fake index: context lines appear;
       without dep: behavior identical to today.
- [ ] 5. White-label roles — extract dialog/switch/slider/toast contracts into
       `ui/roles.py`; refactor existing editor + player markup onto them, byte-
       identical HTML except ARIA additions. Test: snapshot of rendered
       fragments before/after differs only in aria attributes.
