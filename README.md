# ehypergraph-experiments

### Warning: this is experimental research code, developed with the help of generative AI, not a ready library with a stable API.

Experimental equality-saturation engine rewriting terms (tree expressions) and [string
diagrams](https://en.wikipedia.org/wiki/String_diagram) with [discopy](https://github.com/discopy/discopy) on a columnar store that resembles a dataframe.

We call **carrier** the data structure that stores the terms and diagrams, which is a struct-of-arrays (SoA) store that resembles a dataframe, and is based on the theory of [e-hypergraphs](https://arxiv.org/abs/2406.15882) and [enriched union-finds](docs/SEMANTICS_ELEGANT.md).

Tree terms (think of LISP's S-expressions) are simply the coarity-1 fragment of that store.
Expression trees where each operation has more than one output are well represented as string diagrams.

In our data structure, string diagrams of any arity and coarity `(n, m)` are cells in the same struct-of-arrays, and equality lives in a single union-find whose edges carry group labels (the *enrichment*). We use the word **doctrine** (monoidal, symmetric, cartesian, Frobenius, ZX, ...) to refer to the type of category of string diagrams we are rewriting and their structural properties and generators.
The doctrine is given by an enrichment value (on an enriched union-find) instead of being hard-coded in the saturation loop, one flag records if proof production is switched on, every merge is recorded in a proof forest that can be replayed and checked.

The aim is
to see how far one small data structure can go towards both e-graph-style saturation, string-diagram rewriting, and verifiable proof production, grounded in Hadzihasanovic's [directed complexes](https://github.com/ahadziha/alifib) and the e-hypergraphs of Tiurin et al. [e-hypergraphs](https://arxiv.org/abs/2406.15882).

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/overview-dark.svg">
  <img alt="Overview: string diagrams are lowered into one store and one union-find, then saturated by the canonize, rebuild, read, write loop" src="docs/figures/overview-light.svg">
</picture>

A diagram is *lowered* into the carrier: every generator becomes a row (a *cell*) of a table sharded
by grade, arity, coarity and operator, and every wire becomes an id in the enriched union-find. Rules
(grade 2) and theories (grade 3) are rows of the same store. `saturate` then repeats canonize →
rebuild → read → write until the goal holds, nothing changes, or the fuel runs out.

**The data structure**, on the running example of the [egg paper](https://arxiv.org/abs/2004.03082),
extended to two outputs that share an input: `y1 = (a * 2) / 2` and `y2 = a * 2 + b`, with the rules
`strength : x * 2 → x << 1`, `reassoc : (x * y) / z → x * (y / z)`, `div_self : x / x → 1` and
`mul_one : x * 1 → x`. The wire ids, rows and merges are the ones the engine produces. Congruence
alone shares the duplicate `a * 2` before any rule fires.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/carrier-dark.svg">
  <img alt="The carrier on the two-output program: the string diagram with wire ids, the multiplication shard and the rule rows, the union-find classes after saturation, and the congruence step that shares the duplicate a*2" src="docs/figures/carrier-light.svg">
</picture>

**Two rewrites at once.** `strength` and `reassoc` both match in round 1, on redexes that share the
cell `a * 2`. Rewriting in place has to pick one, and picking `strength` first strands `y1` at
`(a << 1) / 2`. Saturation fires both and keeps every alternative in an e-class; `div_self` and
`mul_one` finish in rounds 2 and 3 (matches per round: 2, 1, 1, 0), so `y1 ≡ a`. Panel 4 picks the
cheapest member of each class by hand: the engine's `extract` is still naive and did not draw it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/rewrites-dark.svg">
  <img alt="Two overlapping redexes on the shared a*2; rewriting in place with strength first gets stuck at (a&lt;&lt;1)/2; saturation keeps both as e-classes over rounds R1 to R3; extraction gives y1 = a and y2 = (a&lt;&lt;1) + b" src="docs/figures/rewrites-light.svg">
</picture>

**The loop**, in the order `Carrier.saturate` runs it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/loop-dark.svg">
  <img alt="The saturation loop: lower, canonize, rebuild, done?, read, write, next round; outputs equiv, explain, extract" src="docs/figures/loop-light.svg">
</picture>

**A quantum protocol.** Teleportation as a ZX diagram, proved equal to the plain wire for all four
measurement outcomes under `ZX_ABSORBED` with the explicit ZX axioms: one round and one or two rule
matches, with spider fusion and snake yanking run as canonizers. The strip redraws the chain that
`forward_replay` reports for `a = b = 1`. ZX has generators with two or more outputs, so this run sits
outside the fragment the soundness proof covers (see Status).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/teleport-dark.svg">
  <img alt="Quantum teleportation as a ZX diagram with a Bell pair, CNOT, two measurements and two corrections, reduced to the plain wire by colour change, spider fusion, snake yank and spider fusion" src="docs/figures/teleport-light.svg">
</picture>

The figures are Typst + CeTZ sources in [`docs/figures/`](docs/figures/); `bash docs/figures/build.sh`
regenerates the SVGs.

## Status

This is experimental research code, not a library with a stable API. The test suite passes on
Python 3.14 (CI: `.github/workflows/ci.yml`). Known gaps:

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
docs/         SEMANTICS_ELEGANT.md, SEMANTICS.md, SETUP.md, spec/, figures/.
references/   bibliography (references.bib) and reading notes only; no third-party texts or clones.
scripts/      setup_lean.sh, check_lean.py, fetch_references.py, gen_bib.py.
```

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
