# ehypergraph-experiments — the e-hyp engine

The e-hyp engine is an experimental equality-saturation engine that rewrites terms and string
diagrams on one columnar store. Terms are the coarity-1 fragment of that store; diagrams of any arity
`(n, m)` are cells in the same struct-of-arrays, and equality lives in a single union-find whose edges
carry group labels (the *enrichment*). The doctrine (monoidal, symmetric, cartesian, Frobenius, ZX, …)
is chosen by an enrichment value instead of being hard-coded in the saturation loop, and with proofs
switched on every merge is recorded in a proof forest that can be replayed and checked. The aim is
to see how far one small carrier can go towards both e-graph-style saturation and string-diagram
rewriting, grounded in Hadzihasanovic's directed complexes and the e-hypergraphs of Tiurin et al.
Diagrams come from [discopy](https://github.com/discopy/discopy).

## Status

This is experimental research code, not a library with a stable API. CI
(`.github/workflows/ci.yml`) runs the test suite on Python 3.14. Known gaps:

- the ⊥ e-box (the consistency classes of Tiurin et al.'s e-hypergraphs) is **not shipped**;
  alternatives are joined by a plain union of output classes;
- consequently there is a **soundness gap for generators with two or more outputs** in non-cartesian
  doctrines (soundness holds only for the cartesian, coarity-1 fragment with trivial enrichment);
- only the **egglog** source emitter exists; the egg and Foresight emitters are absent (their test
  notebooks are strict-xfail roadmap stubs);
- the **Lean export is experimental**: the live gate checks a placeholder theorem and passes on any
  boolean verdict, even when Lean rejects the script;
- **box-holes are matched as named constants**: a schematic law over a box hole `f` (e.g. naturality)
  fires only on boxes literally named `f`; wire-holes are true pattern variables.

Read the full list of known issues in the
[status block of `docs/SEMANTICS.md`](docs/SEMANTICS.md#status-and-known-issues) before trusting any
claim in the design documents.

## Layout

```
ehyp/
  core/       the carrier: SoA store, enriched union-find, hashcons, REBUILD, canonizers,
              proofs, Enrichment. numpy + numba.
  functors/   bridges: diagram_carrier (lower), carrier_diagram (extract), carrier_matcher
              (interpreted e-matcher + WRITE), carrier_egglog (source emitter),
              carrier_as_proof_lean (Lean 4 export), proof_render/proof_replay/opaquify.
  rewrite/    the authoring surface on top of discopy.monoidal: holes, rule/equation/theory,
              the vars()/term() tracer, the bind()/metalanguage verbs.
  theories/   18 doctrine presentations (monoidal … zx), one module each.
tests/        unit/ = plain pytest; integration tests are marimo notebooks
              (tests/theories/, tests/functors/, tests/core/carrier.py, tests/rewrite/).
docs/         SEMANTICS_ELEGANT.md, SEMANTICS.md, SETUP.md, spec/.
references/   bibliography (references.bib) and reading notes only; no third-party texts or clones.
scripts/      setup_lean.sh, check_lean.py, fetch_references.py, gen_bib.py.
```

Design history (plans and research notes) is kept out of the repository for now.

## Setup

Requires Python 3.14 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --extra test
.venv/bin/python -m pytest tests/ -q
```

`discopy` is pinned to a git commit in `pyproject.toml`, and `uv.lock` is committed, so `uv sync`
reproduces the tested environment. Tests marked `slow` are deselected by default.

Integration tests are marimo notebooks that also run under pytest; open one with
`uv run marimo run tests/theories/frobenius.py`.

### Optional: the Lean gate

```bash
uv sync --extra test --extra lean
bash scripts/setup_lean.sh
EHYP_LEAN_LIVE=1 .venv/bin/python -m pytest tests/functors/carrier_as_proof_lean.py -q
```

See [`docs/SETUP.md`](docs/SETUP.md). The first live run downloads the mathlib cache (several GB).

### References

`references/` ships notes and a BibTeX file, not the papers or repositories themselves.

```bash
python scripts/fetch_references.py --papers --repos   # arXiv PDFs/sources and pinned repo clones (gitignored)
python scripts/gen_bib.py                             # regenerate references/references.bib
```

## Reading order

1. [`docs/SEMANTICS_ELEGANT.md`](docs/SEMANTICS_ELEGANT.md): the short definition.
2. [`docs/SEMANTICS.md`](docs/SEMANTICS.md): the long-form spec, with rationale and sources.
3. [`ARCHITECTURE.md`](ARCHITECTURE.md): how the code is laid out and which invariants it keeps.

`CONTEXT.md` names the user-facing objects; `CLAUDE.md` is the operating manual for coding agents.

## License

MIT; see [`LICENSE`](LICENSE).
