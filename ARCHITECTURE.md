# ARCHITECTURE — the e-hyp engine

This document governs **repo structure, module contracts, and invariants**. The algebra and the
algorithms live in `docs/SEMANTICS.md` (long form) and `docs/SEMANTICS_ELEGANT.md` (short form); this
file says where things go and what may depend on what, the spec says what they compute. If code and
this file disagree, fix one of them deliberately; do not leave the drift.

> **Status: research code.** The design documents describe intent; read the status block at the top
> of `docs/SEMANTICS.md` for the known soundness gaps before relying on any claim.

| document                | governs                                                              |
| ----------------------- | -------------------------------------------------------------------- |
| `docs/SEMANTICS.md`     | the algebra, the enrichment model, the dynamics, the proofs (cite §) |
| `ARCHITECTURE.md`       | repo structure, module contracts, dependency rules, conventions      |
| `CONTEXT.md`            | vocabulary for the user-facing objects (`Proof`, `Enrichment`, …)    |
| `CLAUDE.md`             | the condensed operating manual for coding agents                     |
| `references/`           | bibliography (`references.bib`) + reading notes; cite `[key]`        |

---

## 0. The one idea

> **Stable boundaries around a swappable core. The algorithms survive a core redesign; the storage
> is replaceable.**

The store layout, the union-find layout and the matcher implementation can be rewritten. The three
boundaries of §1 should not move.

---

## 1. The three stable boundaries

1. **The discopy category interface.** Users author diagrams in discopy (`ehyp.rewrite` sits
   on `discopy.monoidal`). `core.Carrier` duck-types a category without importing discopy:
   `c.id(ty)`, `c.then(f, g)`, `c.tensor(f, g)` take and return `Morphism` values (a frozen record of
   boundary wire ids, `core/carrier.py`); `then` is the boundary pushout (it unions `f.cod` with
   `g.dom` in place), `tensor` juxtaposes boundaries. The laws hold **up to e-graph equality**
   (`Morphism.equiv`), not `==`. `c.union(other)` absorbs another carrier in place and returns `self`
   (`union_immutable` copies first). `Carrier.dom`/`Carrier.cod` exist for duck-typing and return
   `None`. Carrier is not a `discopy.cat.Category` subclass.
2. **The functor boundary.** Numpy/numba data becomes Python/discopy objects only in the functor
   modules: `functors/diagram_carrier.py` (lowering, the numpy entry), `functors/carrier_diagram.py`
   (extraction, the numpy exit), and the modules that build on them (`proof_render.py`,
   `proof_replay.py`, `opaquify.py`, the emitters).
3. **The operator algebra.** `intern` / READ / WRITE / REBUILD plus the enriched union-find interface
   `fresh` / `canon` / `assert_eq` / `eq` (`core/_uf.py`).

---

## 2. Repo layout

```
<repo>/
  README.md  ARCHITECTURE.md  CONTEXT.md  CLAUDE.md  LICENSE  pyproject.toml  uv.lock  lean-toolchain
  ehyp/
    core/                        # the carrier — numpy + numba
      __init__.py                #   re-exports the public surface
      carrier.py                 #   Carrier, Morphism, CarrierStats (category ops, intern, saturate, equiv, explain)
      _store.py                  #   SoAStore: shards keyed (grade, n_in, n_out, op_id); Shape = one shard
      _uf.py                     #   UnionFind interface + IntUF (parent/sign/val arrays, numba find/union)
      _valuegroup.py             #   the label groups (Trivial, Sign, AdditiveInt, Braid, PhaseCodec, …), ValuedUF
      _hashcons.py               #   per-shard numba hashcons
      _symbols.py                #   SymbolTable + GidAllocator (grade tag in the gid)
      _rebuild.py                #   REBUILD: congruence closure by signature refinement (worklist)
      _canonizer.py              #   the canonizer ladder (SpiderFusion, PiCommute, SnakeYank) + WireSymmetry
      _convex.py                 #   convexity gate: needs_convex_for_rule, is_convex
      _additive.py               #   Q_ext extraction quantales (tropical, log-prob, boolean) + extract
      _read.py                   #   MatcherCache — the late-bound matcher plug
      _mutability.py             #   @immutable_option (copy-first variants of in-place ops)
      enrichment.py              #   Enrichment(G, h, Q_uf, add, W), Supply, Tier, doctrine presets
      proof.py                   #   ProofForest, ProofTree, Proof, verify_proof, render/verify plugs
    rewrite/                     # authoring surface on discopy.monoidal
      __init__.py                #   Hole/VarTy/VarBox/HoleBox, OpBox, Rule/rule/rulestr/equation, Theory/theory, vars/term
      _trace.py                  #   vars()/term() tracer → coarity-1 diagrams
      _metalanguage.py _verbs.py #   bind(<discopy module>) and the lazy verbs (saturate, explain, extract, lean, …)
      _equation.py _alpha.py _phasevar.py _operator_syms.py
    functors/
      __init__.py                #   re-exports; installs the proof render + verify backends into core.proof
      diagram_carrier.py         #   lower / lower_rule / lower_theory (discopy → carrier)
      carrier_diagram.py         #   extract_diagram / extract_to_diagram (carrier → discopy)
      carrier_matcher/           #   _walk (theory cell → TheoryWalk), _ematch (TheoryMatcher), _write (WRITE),
                                 #   _driver (saturate_with_theory), _proof_check, _variadic
      carrier_egglog/            #   egglog source emitter + CLI runner
      carrier_as_proof_lean/     #   Lean 4 / mathlib4 export (experimental, §7)
      proof_render.py            #   discopy drawing of a Proof
      proof_replay.py            #   destructive replay (forward_replay, saturate_destructive)
      opaquify.py                #   Enrichment Descent (hide structural generators as opaque boxes)
      _enrichment_for.py         #   enrichment_for(doctrine) → the preset Enrichment
      _phase.py                  #   ZX phase as an analysis value
    theories/                    # 18 doctrine presentations, one module each (§4.4)
  tests/                         # §8a
  docs/                          # SEMANTICS_ELEGANT.md, SEMANTICS.md, SETUP.md, spec/, figures/ (README figures, Typst + CeTZ)
  references/                    # references.bib, repos.toml, notes per paper/repo
  scripts/                       # setup_lean.sh, check_lean.py, fetch_references.py, gen_bib.py
```

---

## 3. The dependency layering

| module      | imports at module load                       | deliberate late-bound imports (inside functions)                                      | never imports                  |
| ----------- | -------------------------------------------- | ------------------------------------------------------------------------------------- | ------------------------------ |
| `core`      | numpy, numba, stdlib                         | `functors.diagram_carrier.lower` in `Carrier.intern`                                  | discopy, `rewrite`, `theories` |
| `rewrite`   | `discopy`                                    | `core` + `functors` in `_equation.py` / `_metalanguage.py` (the verbs), `functors._phase` | `theories`                     |
| `theories`  | `discopy`, `rewrite`, earlier `theories` rungs | —                                                                                   | `core`, `functors`             |
| `functors`  | `core`, `discopy`, numpy                     | `rewrite` helpers, `lean_interact` (only when the live Lean gate is on)               | `theories`                     |
| `tests`     | anything                                     | —                                                                                     | —                              |

The late-bound imports are the design, not leaks: `core` and `rewrite` stay importable on their own,
and the cycle `core ↔ functors` is closed at call time. Three plugs work the same way:

- **Matcher plug.** `Carrier.matcher_cache` is a `MatcherCache` (`core/_read.py`) mapping a theory
  gid to a matcher. `functors.carrier_matcher.compile_matcher(carrier, gid)` fills it and arms the
  carrier; `Carrier.saturate` calls `matcher_cache[theory_gid].run(carrier)` each round. A missing
  entry raises `NotImplementedError("matcher-unwired …")` instead of silently reaching a fixpoint.
- **Render plug.** `core.proof.set_render_backend` is installed by `functors.proof_render.install()`
  (run on `import ehyp.functors`), giving `Proof.draw` / `.replay` / mimebundle.
- **Verify plug.** `core.proof.set_verify_backend` is installed with
  `carrier_matcher.verify_hooks_for`, so `Proof.verify()` re-derives congruence and rule-application
  leaves from the store instead of trusting them.

`polars` and `llvmlite` are never imported by `ehyp/` (llvmlite is installed only as a numba
dependency). External rewrite engines are never imported as Python libraries (§9).

---

## 4. Module contracts

### 4.1 `core/` — the carrier

**One columnar store, one union-find, one saturation loop.**

- **Store (`_store.py`).** A struct-of-arrays of `int64`, one row per cell, sharded by
  `(grade, n_in, n_out, op_id)`. A row holds `gid`, `src[n]`, `tgt[m]`, an interned analysis-value
  id `val` (e.g. a spider phase; `0` = no value) and a `sign` column that is written at intern time
  but not read by matching or REBUILD. Grade 0 = wires, 1 = boxes, 2 = rules, 3 = theories: a theory
  is a cell (`lower_theory` interns it), so program and data share the store. Cells lowered from rule
  patterns are tracked in `store.program_cells` and are never matched as data. Cells are
  append-only; congruence duplicates are marked dead, not removed.
- **Enriched union-find (`_uf.py`).** The one equality authority, interface
  `fresh() → id`, `canon(x) → (root, σ, v)`, `assert_eq(a, b, sign, val)`, `eq(a, b)`. The labels
  `σ ∈ G` and `v ∈ Q_uf` live on the union-find's own arrays (`IntUF._parent/_sign/_val`), are
  folded during `find` and re-based by path compression. With trivial groups the arithmetic is the
  identity and `find` is a plain union-find. `IntUF` supports the ℤ/2-XOR sign fold and an additive
  value fold; non-abelian labels need `_valuegroup.ValuedUF`, which exists but is not wired into a
  preset.
- **Hashcons (`_hashcons.py`).** Per-shard numba open addressing; the key is σ-aware, so `f(x)` and
  `f(H·x)` are different cells. `Enrichment.hashcons == False` (Markov) suspends the functional
  dependency.
- **REBUILD (`_rebuild.py`).** Congruence closure: bucket live cells by signature
  `(op, canon(src) up to the operator's leg symmetry, val)`, merge each output leg positionally,
  record a `CONGRUENCE` proof step with the leg permutation, mark the duplicate dead. Per-leg output
  merging is the source of known issue (1) in `docs/SEMANTICS.md`.
- **Canonizers (`_canonizer.py`).** The enrichment's `canonizers` tuple (spider fusion, ZX
  π-commute, snake yanking) runs in place before congruence and is iterated with REBUILD to a joint
  fixpoint. Leg symmetry per operator is a `WireSymmetry` (`Symmetric`, `Free`, `Cyclic`).
- **Enrichment (`enrichment.py`).** `Enrichment(G, h, Q_uf, add, W)`: `G` the edge sign group,
  `h` the truncation (`-1` no proofs, `≥ 0` proofs), `Q_uf` the edge value group, `add` additive
  vs destructive, `W: Supply` the supplied structure from which the absorption flags derive. Presets:
  `MONOIDAL`, `SYMMETRIC`, `CARTESIAN`, `MARKOV`, `COMPACT_CLOSED`, `RIGID`, `PIVOTAL`, `RIBBON`,
  `FROBENIUS`, `ZX`, `ZX_EXPLICIT`, `ZX_ABSORBED`, `BRAIDED`. `derive_tier` reads a tier
  (SAFE/AMBER/RED/OUT) off the enrichment; no code path branches on a doctrine name.
- **Proofs (`proof.py`).** With `h ≥ 0` a `ProofForest` records one edge per merge (`APPLY`,
  `CONGRUENCE`, `DEFINITION`); `Carrier.explain(a, b)` returns a `Proof`. `verify_proof` is
  store-free; every shipped recording site stores the identity label `(0, 0)`, so the label fold it
  performs is currently vacuous (known issue (6)).
- **Extraction quantales (`_additive.py`).** `Q_ext` (tropical / log-prob / boolean) is a
  post-saturation overlay and never touches the union-find. The ⊥ e-box of `[tiurin-2024-e-hypergraphs]`
  is **not** implemented.
- **Carrier (`carrier.py`).** `Carrier(theory=None, enrichment=MONOIDAL, *, source_category=None,
  fuel=-1, proofs=None)`. Public surface: the §1 category ops, `intern(diagram)`, `saturate(fuel=,
  until=)`, `equiv(a, b)`, `boundary_equiv(a, b)` (cocommutative output legs), `explain(a, b)`,
  `stats()`, `view_cells_at(grade)`, `.enrichment`, `.source_category`, `.matcher_cache`.
- **Invariants.** Interface algebraic, hot loops numba. No copy unless asked (`immutable=True` on
  `@immutable_option` methods, `union_immutable`). One store, one union-find, one loop.

### 4.2 `rewrite/` — the authoring surface

A thin layer on `discopy.monoidal`: rules and theories **are** discopy diagrams with special boxes.
Holes: `VarTy(x)` (wire hole, a `?`-prefixed `Ty`) and `VarBox(x, dom, cod)` / `HoleBox` (box hole,
matched as a constant head by name). `OpBox` carries the op symbol. Rule language: `rule(lhs, rhs)`,
`equation(lhs, rhs)`, `rulestr("x + y", "y + x")`, `theory(*rules)`. The `vars()`/`term()` tracer
produces coarity-1 diagrams. `bind(<discopy module>)` returns a `Metalanguage` whose verbs (saturate,
explain, extract, verify, Lean emit/check, minimize) late-bind into `core`/`functors`. There is no
lowering here and no `+`/join primitive: equality is authored as `equation(a, b)`.

### 4.3 `functors/` — the bridges

A functor module **delegates**; it does not own a saturation loop (the loop is `Carrier.saturate`;
`saturate_with_theory` is a thin driver around it and around the destructive path).

- **(a) `diagram_carrier.py`** — `lower(carrier, diagram)` interns a discopy diagram (monoidal and
  above: swaps, copy/discard, cups/caps, traces, spiders) as cells and returns its output frame;
  absorbs structure according to the enrichment. `lower_rule` → grade-2 cell; `lower_theory` →
  alpha-renames, lowers each rule, marks the pattern cells as program, interns one grade-3
  `("theory_set", name)` cell and returns its gid.
- **(b) `carrier_diagram.py`** — `extract_diagram(carrier, wire)` (min-cost, `TropicalQuantale` by
  default) and `extract_to_diagram(carrier, dom_wires, cod_wires)` rebuild a discopy diagram. The
  round-trip `extract(lower(d)) ≅ d` is tested in `tests/functors/carrier_diagram.py`.
- **(c) `carrier_matcher/`** — the matcher path:
  `walk_theory_cell(carrier, gid) → TheoryWalk` (`_walk.py`: each rule's LHS/RHS read as a
  conjunctive query of grade-1 pattern cells) → `compile_matcher(carrier, gid)` (builds one
  `TheoryMatcher`, stores it in `matcher_cache[gid]`, arms the carrier) →
  `TheoryMatcher.run(carrier, mask=None)` (`_ematch.py`). `run` scans live data cells, joins the
  conjuncts by backtracking on union-find roots, filters by label (colour signature, values, leg
  symmetry), applies the convexity gate `core._convex.needs_convex_for_rule` + `is_convex` where the
  rule needs it, then performs WRITE (`_write.py`: find-or-create the RHS cells, mint fresh wires
  for RHS-only intermediates, `assert_eq` at the identity label, record `APPLY`) and returns the
  merges. **The unit is the theory**: one matcher per theory; `mask` is an integer bitmask (bit `i`
  ⇔ rule `i`, default all) that selects which rules fire. `Carrier.saturate` calls `run` without a
  mask; `saturate_with_theory(..., mask=)` passes one. Destructive mode (`add=False`) goes through
  `TheoryMatcher.rewrite_once` driven by `proof_replay.saturate_destructive`. An earlier llvmlite JIT
  of the matcher was abandoned in favour of this interpreted matcher and is not included.
- **(d) `carrier_as_proof_lean/`** — Lean 4 / mathlib4 export (experimental; §7).
- **(e) `carrier_egglog/`** — `emit_egglog` writes egglog source text; `run_egglog` runs the
  external `egglog` CLI in a subprocess. There are no egg or Foresight emitters; their notebooks in
  `tests/functors/` are strict-xfail stubs (§6).
- **Proof surface.** `proof_replay.py` turns a proof into a forward destructive chain
  (`forward_replay`), `proof_render.py` draws it, `opaquify.py` implements Enrichment Descent
  (re-posing absorbed structural steps as explicit rule firings).

### 4.4 `theories/` — doctrine presentations

One module per discopy category module, authored with `rewrite.bind(<discopy module>)` over real
discopy diagrams, built incrementally by importing the previous rung:

```
monoidal → symmetric → cartesian | markov | compact_closed → frobenius → hypergraph | ssfa | zx
monoidal → braided → balanced
monoidal → closed → rigid → pivotal → ribbon
monoidal → traced
hopf, interacting_s_hopf   (stand-alone, on discopy.symmetric)
```

Each module exports `axioms: Theory` plus named constants. Which laws hold in practice depends on the
enrichment chosen by `functors.enrichment_for` (absorbed laws hold with zero firings). Several
presentations are partial as stand-alone axiom sets; each module docstring has a `Status:` line.
Ground each law against `[selinger]` + `[guiraud]` and the corresponding mathlib class.

---

## 5. Locked decisions

1. **Core duck-types discopy, mutable, no import** (§1). Conformance is the notebook
   `tests/core/carrier.py` (identity, associativity, interchange up to `equiv`, union) plus the
   lower/extract round-trip.
2. **Terms are the coarity-1 fragment**, produced by the `rewrite` tracer; there is no separate term IR.
   The SymbolTable lives in `core`.
3. **Matcher = one interpreted matcher per theory**, rule selection by bitmask (§4.3c). No external
   pattern type, no per-rule kernel, no per-rule cache key: `MatcherCache` is keyed by theory gid.
   Topological soundness is argued only from `[hadzihasanovic-2024-book]`,
   `[hadzihasanovic-alifib]` and `[hadzihasanovic-rewalt]`.
4. **External engines via generated source only** (§9).

---

## 6. Roadmap stubs — strict xfail

A test for a component that does not exist yet is written anyway and wrapped in
`@unwired(category=…)` (`tests/_harness.py`): a strict `pytest.mark.xfail` that accepts only the
"not wired" exceptions. When the component lands the test XPASSes, strict mode fails CI, and the
wrapper must be removed. Current users: the egg and Foresight emitter notebooks. Known-failing cells of
the theorem matrix are listed explicitly in `tests/theories/_xfail.py`. Never delete a failing test to
go green.

---

## 7. Lean export (`functors/carrier_as_proof_lean/`)

Status: experimental. The package emits Lean source for an equation and its replayed proof; the live
gate in `tests/functors/carrier_as_proof_lean.py` checks a placeholder theorem (`f = f` in the
symmetric doctrine) and only asserts that the kernel returned a verdict. Setup: `docs/SETUP.md`.

**Structure.**

| module                 | role                                                                                   |
| ---------------------- | -------------------------------------------------------------------------------------- |
| `_lean_cat.py`         | typed Lean AST (`LeanType`, `LeanTerm`, `LeanTactic`, `LeanCalc`, `LeanTheorem`, `LeanFile`, …) |
| `_signature.py`        | `Signature`: deterministic Lean names for discopy objects and boxes                    |
| `_functor_type.py`     | `f_type : Ty → LeanType` (strict monoidal)                                             |
| `_functor_term.py`     | `f_term : Diagram → LeanTerm` (`>>` → `≫`, `@` → `⊗`; `f_term(f >> g) == f_term(f) >> f_term(g)` is tested) |
| `_functor_proof.py`    | `f_proof : ProofTree → LeanCalc`; one `calc` step per replay step (`rw` / `simp` / `congr` / `rfl`) |
| `_bridge.py`           | `replay_to_lean`: a `ReplayChain` from `forward_replay` → Lean `ProofTree`             |
| `_doctrine_table.py`, `_functor_doctrine.py` | doctrine name → header (mathlib imports, namespace, opens) |
| `_pretty.py`           | `to_source`: AST → Lean text                                                           |
| `__init__.py`          | `emit`, `emit_from_replay`, `lean_available`, `check`                                  |

**Binding principles.**

1. **mathlib4 is the only source of Lean names.** Never invent a Lean name, notation, typeclass or
   lemma; verify each construct against mathlib4 at the version matching `lean-toolchain`. The
   per-doctrine import lines in `_doctrine_table.py` are currently best-effort and the
   axiom-to-lemma mapping does not exist yet.
2. **Soundness over green.** A mapping follows the categorical principle (a strict monoidal functor
   discopy → mathlib), never a special case to make one test pass. A script that fails to check
   means either the functor is wrong or the rule is unsound; report which.
3. **Total and structure-preserving.** Objects → objects, boxes → hypotheses, `>>` → `≫`,
   `@` → `⊗`, identities → `𝟙`; recurse over discopy's own structure (`Diagram.inside`, `Ty.inside`),
   never over a bespoke re-encoding. A new diagram constructor maps to a specific mathlib construct.
4. **Transmit the certificate; do not ask Lean to search.** The engine already has the step sequence;
   the export is an explicit `calc` chain. Search tactics (`simp` for absorbed structural steps today,
   `grind`, …) are a stopgap or a debugging aid, not the intended discharge.
5. **Determinism.** The same input emits byte-identical Lean source (`Signature` names are
   idempotent), so source-level golden tests are meaningful.
6. **Three outcomes.** `check(source)` returns `True` (accepted), `False` (rejected, or the server
   failed) or `None` (gate off or `lean_interact` missing). A missing toolchain must never crash a
   test run; a skipped live gate is not a pass, and `tests/conftest.py` says so.

---

## 8. The soundness ladder

1. **Per-doctrine theorems** (`tests/theories/`, `tests/_theorem.py`): each doctrine notebook states
   theorems with an expected verdict, run across configurations (proofs on/off, absorbed/explicit,
   descent) by the matrix in `tests/unit/theories/test_matrix.py`; every `True` with proofs on is
   re-checked by `Proof.verify()`.
2. **The Lean gate** (§7): optional and experimental.

---

## 8a. Integration tests ARE marimo notebooks

**Unit tests** check one module and are plain pytest under `tests/unit/` (mirroring `core/`,
`functors/`, `rewrite/`, `theories/`). **Integration tests** witness a property of the assembled
system (a doctrine law, the category conformance, the lower/extract round-trip, the Lean gate) and are
**marimo notebooks** that pytest also collects: `tests/theories/<doctrine>.py`,
`tests/functors/<functor>.py`, `tests/core/carrier.py`, `tests/rewrite/*.py`. Templates live in
`tests/_templates/`; shared presenters in `tests/_notebook.py`.

Rules:

- **Three layers per file:** (1) module-level `test_*` functions — pure logic, never import marimo,
  **return** their result; (2) `@app.cell` functions — `import marimo as mo` in the first cell only;
  (3) `if __name__ == "__main__": app.run()`.
- **Return, do not print**, the final expression of a cell. No cross-cell mutation; no `if`/`try`
  guards around cells; formulae via `mo.md(r"$…$")`; PEP 723 header; `uvx marimo check <file>`
  before committing.
- **Anatomy:** introduction (the theorem) → setup → the category's presentation → starting diagrams →
  per test: a markdown cell, one ingredients cell, one `test_<name>()`, and a display cell that returns
  the proof step by step.

`pyproject.toml` collects both `test_*.py` and notebook modules under `tests/`; `slow` tests are
deselected by default; pytest's "test returned non-None" warning is silenced because notebook tests
return their result.

---

## 9. External engines

- **Generated source only.** egg / egglog / Foresight are never imported as Python packages.
  `functors/carrier_egglog/` emits egglog text and shells out to an installed `egglog` binary
  (`cargo install egglog`); the egglog notebook skips its CLI tests when the binary is missing.
- No cross-engine benchmark harness is included.

---

## 10. Build & dependencies

- **Python:** 3.14 (`requires-python >= 3.14`, `.python-version`).
- **Runtime:** `numpy`, `numba`, `discopy` (pinned to a git commit in `pyproject.toml`).
- **Extras:** `test` (`pytest`, `marimo`); `lean` (`lean-interact`,
  imported only when `EHYP_LEAN_LIVE=1`).
- **Lock:** `uv.lock` is committed; `uv sync --extra test` reproduces CI.
- **CI:** `.github/workflows/ci.yml` runs `pytest tests/` on Python 3.14.
- **Not dependencies:** polars, jax, snake-egg, egglog (Python), llvmlite as a direct import.

---

## 11. Anti-patterns

- A plain union-find, or the union-find labels stored as columns on the cell tables.
- A second store, loop or matcher; a side dict for alternatives.
- `core` importing discopy, `rewrite` or `theories`, or importing `functors` at module load.
- A `DiagramLike` protocol, or a lowering function in `rewrite`.
- Numpy/numba data turning into discopy objects outside the functor modules.
- Calling egg / egglog / Foresight as Python libraries.
- Imperative code on the interface, or a non-numba hot loop in `core`.
- Using polars for matching; reintroducing a codegen/JIT matcher alongside the interpreted one.
- Matching rules one by one with per-rule kernels or caching by rule; the theory is the unit and the
  mask selects rules.
- Citing a topological-soundness source other than the three in §5.3.
- Deleting a failing test to go green; pasting wall times into prose.
- Writing an integration test as plain pytest, or `print`ing in a marimo cell.
