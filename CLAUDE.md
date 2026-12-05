# e-hyp engine — operating manual for coding agents

Equality saturation **and** string-diagram rewriting on **one** columnar carrier, with recorded
proofs, an experimental Lean 4 export, and an egglog source emitter. **One backend**: terms are the
coarity-1 fragment of the carrier; there is no separate term engine.

> **Read first:** `ARCHITECTURE.md` (structure + invariants) and `docs/SEMANTICS.md` (the algebra +
> algorithms; start with its *Status and known issues* block). `docs/SEMANTICS_ELEGANT.md` is the
> short definition. This file is the condensed manual; cite a spec `§` for non-trivial work.

> **Current state:** research code; CI runs `pytest tests/` on Python 3.14. Known gaps: the ⊥ e-box
> is not shipped; per-leg output merging is unsound for multi-output generators in non-cartesian
> doctrines; only the egglog emitter exists (egg/Foresight notebooks are strict-xfail stubs); the Lean
> gate checks a placeholder theorem and passes on any boolean verdict; box-holes (`HoleBox`) match only
> boxes with the same name.

---

## The one rule

**Stable boundaries, swappable core.** The store/UF/matcher may be rewritten; these three boundaries
must not move:

1. **discopy category interface** — users author discopy diagrams (`ehyp.rewrite`); `core`
   duck-types a category without importing discopy: `Carrier.then`/`tensor`/`id` take and return
   `Morphism` values (boundary wire ids), `then` unions `f.cod` with `g.dom` in place, laws hold up to
   e-graph equality (`c.then(c.id(A), f).equiv(f)`, not `==`); `union` absorbs another carrier and
   returns `self`; `Carrier.dom`/`cod` return `None`. Carrier is not a `discopy.cat.Category` subclass.
2. **functor boundary** — numpy↔Python/discopy happens only in `functors/diagram_carrier.py` (lower)
   ↔ `functors/carrier_diagram.py` (extract) and the functor modules built on them
   (`proof_render.py`, `proof_replay.py`, `opaquify.py`, the emitters).
3. **operator algebra** — `intern` / READ / WRITE / REBUILD + the enriched UF
   (`fresh`/`canon`/`assert_eq`/`eq`).

---

## Module map

```
ehyp/
  core/       the carrier. numpy + numba; no discopy.
              carrier.py (Carrier, Morphism) · _store.py (SoA shards keyed (grade,n_in,n_out,op_id))
              _uf.py (enriched UF: σ∈G, v∈Q_uf on the pointer arrays) · _hashcons.py · _symbols.py
              _rebuild.py (congruence) · _canonizer.py (spider fusion / π-commute / snake yank)
              _convex.py (convexity gate) · _additive.py (Q_ext extraction quantales)
              _read.py (MatcherCache plug) · enrichment.py (Enrichment(G,h,Q_uf,add,W), presets)
              proof.py (ProofForest, Proof, verify_proof)
  rewrite/    authoring surface on discopy.monoidal: holes (VarTy/VarBox/HoleBox), OpBox,
              rule/rulestr/equation/theory, vars()/term() tracer, bind() metalanguage verbs.
  functors/   diagram_carrier.py (lower/lower_rule/lower_theory) · carrier_diagram.py (extract)
              carrier_matcher/ (_walk → TheoryWalk; _ematch → TheoryMatcher; _write = WRITE;
                                _driver.saturate_with_theory; _proof_check; _variadic)
              carrier_egglog/ (emit + CLI runner) · carrier_as_proof_lean/ (Lean 4, experimental)
              proof_render.py · proof_replay.py · opaquify.py · _enrichment_for.py · _phase.py
  theories/   18 doctrine presentations, authored with rewrite.bind(<discopy module>), built
              incrementally (monoidal → symmetric → … → zx).
tests/        unit/ = plain pytest; integration tests = marimo notebooks
              (tests/theories/, tests/functors/, tests/core/carrier.py, tests/rewrite/).
docs/         SEMANTICS_ELEGANT.md, SEMANTICS.md, SETUP.md, spec/, figures/ (Typst + CeTZ; build.sh).
references/   references.bib + notes only; scripts/fetch_references.py fetches texts/clones (gitignored).
```

---

## Hard invariants

**Dependency layering** (late-bound = an import inside a function, deliberate):

|module|imports at load|late-bound|must NOT import|
|---|---|---|---|
|`core`|numpy, numba|`functors.diagram_carrier.lower` in `Carrier.intern`|discopy, `rewrite`, `theories`, polars, llvmlite|
|`rewrite`|discopy|`core`, `functors` (verbs, `Equation`)|`theories`|
|`theories`|discopy, `rewrite`, earlier rungs|—|`core`, `functors`|
|`functors`|`core`, discopy, numpy|`rewrite` helpers, `lean_interact`|`theories`, polars, llvmlite|

- **No escape.** A numpy/numba object becomes a Python/discopy object only in the functor modules.
  discopy on a hot path = bug.
- **Enrichment on the UF pointer.** The edge labels `(σ, v)` live on `IntUF`'s parent/sign/val arrays,
  folded in `find`; never add label columns to the cell tables. With trivial groups `find` is a plain
  UF. Cell rows carry only an interned analysis value `val` (e.g. a phase), which is part of the
  congruence key.
- **One store, one union-find, one loop.** `Carrier.saturate` is the loop; no side dict for alternatives.
- **Late-bound plugs.** `core` never imports `functors` at load. `Carrier.matcher_cache`
  (`MatcherCache`, keyed by theory gid) is filled by `functors.carrier_matcher.compile_matcher`;
  `Proof` render/verify backends are installed on `import ehyp.functors`.
- **Matcher path.** `lower_theory` interns the theory as a grade-3 cell →
  `walk_theory_cell(carrier, gid)` → `TheoryWalk` → `compile_matcher(carrier, gid)` → one
  `TheoryMatcher` → `TheoryMatcher.run(carrier, mask)` = scan live cells, backtracking join on UF
  roots, label filter, convexity gate (`core/_convex.py::needs_convex_for_rule`), WRITE.
- **Category ops are eager and in place**; copies only when asked (`immutable=True` on
  `@immutable_option` methods, `union_immutable`).
- **Interface algebraic, hot loops numba.**
- **External engines via generated source only** — never import `snake_egg` / `egglog` / foresight.

---

## Locked decisions

1. **core duck-types discopy, mutable, no import.** Conformance = `tests/core/carrier.py` + the
   `diagram_carrier`/`carrier_diagram` round-trip (`tests/functors/carrier_diagram.py`).
2. **Terms = the `rewrite` tracer** (coarity-1 diagrams); no term IR; the SymbolTable is in `core`.
3. `ARCHITECTURE.md` is always on.
4. **Matcher = one interpreted matcher per theory.** The unit is the theory (a grade-3 cell), not the
   rule; an integer bitmask `mask` (bit i ⇔ rule i) selects which rules fire; scheduling is mask
   reweighting. No external pattern type, no per-rule kernel, no per-rule cache key. An earlier
   llvmlite JIT was abandoned and is not in this repo. Topological-soundness sources:
   `[hadzihasanovic-2024-book]`, `[hadzihasanovic-alifib]`, `[hadzihasanovic-rewalt]` only.

---

## Dev workflow

```bash
uv sync --extra test                                   # Python 3.14; uv.lock is committed
.venv/bin/python -m pytest tests/ -q                   # everything (slow deselected by default)
.venv/bin/python -m pytest tests/unit -q               # unit tests only
.venv/bin/python -m pytest tests/theories/frobenius.py -q   # one doctrine notebook
uv run marimo run tests/theories/frobenius.py          # present a notebook
uvx marimo check tests/theories/frobenius.py           # lint a notebook before commit
# optional live Lean gate (docs/SETUP.md)
bash scripts/setup_lean.sh
EHYP_LEAN_LIVE=1 .venv/bin/python -m pytest tests/functors/carrier_as_proof_lean.py -q
# references (gitignored texts/clones) and bibliography
python scripts/fetch_references.py --papers --repos
python scripts/gen_bib.py
```

Record durable conclusions in `docs/`, not wall times.

---

## Integration tests = marimo notebooks (docs = tests)

Every integration test is a marimo notebook; every unit test is plain pytest (`ARCHITECTURE.md §8a`).
Integration = witnesses a theorem / foundational property (a doctrine law, conformance, the
lower↔extract round-trip, the Lean gate) → `tests/theories/`, `tests/functors/`, `tests/core/`,
`tests/rewrite/`. Unit = one module → `tests/unit/`.

Non-negotiables:

- **3 layers:** module-level `test_*` (pure logic, **no marimo import**, **returns** its result) ·
  `@app.cell` (`import marimo as mo` in the **first cell only**) · `if __name__ == "__main__": app.run()`.
- **Do not `print` — return the final expression.** PEP 723 header; `mo.md(r"$…$")` for formulae; no
  cross-cell mutation; no `if`/`try` cell guards; `uvx marimo check` before commit.
- **Anatomy:** intro (the theorem) → setup → the category's presentation → starting diagrams →
  _per test:_ a markdown cell, **one ingredients cell**, **one `test_<name>()`**, a display cell that
  **returns** the proof step by step.
- Missing components get a strict-xfail `@unwired(category=…)` rail (`tests/_harness.py`); known
  failing matrix cells go in `tests/theories/_xfail.py`.

---

## Don't

DO NOT reintroduce a plain UF or σ/v label columns on the cell tables · DO NOT add a second
store/loop/matcher or a side dict for alternatives · DO NOT add a `DiagramLike` protocol · DO NOT add
lowering to `rewrite` · DO NOT import `functors` from `core` at module load · DO NOT escape numpy
outside the functor modules · DO NOT import PyO3/Python engine bindings (egg, egglog, foresight) · DO NOT
use polars for matching · DO NOT add a codegen/JIT matcher beside the interpreted one · DO NOT compile
or cache per rule (the unit is the theory; rule selection is the `mask`) · DO NOT cite a topological-
soundness source other than `[hadzihasanovic-2024-book]` / `[hadzihasanovic-alifib]` /
`[hadzihasanovic-rewalt]` · DO NOT write imperative interface code or non-numba hot loops in `core` ·
DO NOT delete a failing test to go green · DO NOT write an integration test as plain pytest · DO NOT
`print` in a marimo cell (return the final expression).
