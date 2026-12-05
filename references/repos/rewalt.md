---
type: repo
key: hadzihasanovic-rewalt
name: rewalt
title: "rewalt: a toolkit for higher-dimensional diagram rewriting"
authors: [Hadzihasanovic, Kessler]
year: 2022
repo_url: "https://github.com/ahadziha/rewalt"
paper: hadzihasanovic-2022-data-structures-diagram-rewriting
arxiv: "2209.09509"
entry_points: ["rewalt/ogposets.py", "rewalt/shapes.py", "rewalt/diagrams.py", "rewalt/strdiags.py", "rewalt/hasse.py"]
fetch: "python3 scripts/fetch_references.py --repos --only rewalt"
summary: >
  The reference Python implementation of diagrammatic sets: oriented graded posets (OgPoset/El/GrSet/
  GrSubset/Closed/OgMap), regular molecules as a Shape subtype with the O(n^3 log n) traversal canonical
  form, the DiagSet type theory, and string-diagram / Hasse-diagram visualisation with TikZ output. Also
  ships full simplicial sets and cubical sets with connections.
consult_for: >
  The CONCRETE oriented-graded-poset / regular-molecule data structures and algorithms (the Poincare-dual
  of our e-computad diagram layer): face_data/coface_data, boundary/roundness, the Shape canonical form,
  pasting/atom constructors, subdiagram matching (to_inputs/to_outputs), and TikZ diagram rendering.
---

# rewalt (upstream reference)

**Upstream:** https://github.com/ahadziha/rewalt · **Docs:** https://rewalt.readthedocs.io ·
**Paper:** Hadzihasanovic & Kessler (2023), *Data Structures for Topologically Sound Higher-Dimensional
Diagram Rewriting*, ACT 2022 ([arXiv:2209.09509](https://arxiv.org/abs/2209.09509)) `[hadzihasanovic-2022-data-structures-diagram-rewriting]` ·
**Cite as:** Hadzihasanovic & Kessler, *rewalt* `[hadzihasanovic-rewalt]`.

Pure-Python toolkit for **higher-dimensional diagram rewriting** = the implementation of **diagrammatic
sets** (arXiv:2007.14505). A diagrammatic set built in `rewalt` presents a finite CW complex and each diagram
presents a valid homotopy in it — *"topologically sound"*. License: BSD-3-Clause.
Fetch a local clone with `python3 scripts/fetch_references.py --repos --only rewalt` (into `references/repos/rewalt/`, gitignored; pinned in `references/repos.toml`).

## Why this matters here (the dual model)
`rewalt` is the **Poincaré-dual** of our e-computad diagram layer: it encodes a diagram's shape as a
**face poset + orientation** (an oriented graded poset — faces are codim-1 *cells*), where we encode the same
content as a **string-diagram / e-hypergraph** (faces are *wires*). Reading `rewalt` shows concretely what the
"oriented graded poset" data structure and its algorithms look like in code, and what we would need to add to
reach topological soundness / a whole-shape canonical form (see `docs/SEMANTICS.md` §3 and §9 for the
carrier and its soundness boundary).

## Module map / when to consult

- **`rewalt/ogposets.py`** (2836 LOC) — the substrate. `OgPoset` (the `face_data`/`coface_data` pair),
  `El` (an `(n,k)` element overlay), `GrSet`/`GrSubset` (graded sets), `Closed` (closed subsets, with
  `.isround` and `.boundary([sign,n])`), `OgMap`/`OgMapPair` (boundary-preserving maps, `.then`, `.pushout`).
  **Consult for:** the exact in-memory layout, boundary/roundness computation, pushouts of inclusions.
- **`rewalt/shapes.py`** (2270 LOC) — `Shape` (regular molecules as an `OgPoset` subtype) with constructors
  `point()`, `atom(u,v)`, `paste(u,v,[k])`, plus the **deterministic traversal / O(n³ log n) canonical form**
  (the unique-representation result). Also `Simplex`/`Cube` shapes (simplicial/cubical with connections).
  **Consult for:** the canonical form / isomorphism algorithm; the Point/Atom/Paste grammar in code.
- **`rewalt/diagrams.py`** (2232 LOC) — `DiagSet` and diagrams: the **type-theory layer** (`add`, `paste`,
  `unit`, `lunitor`/`runitor`, degeneracies), and **pasting along subdiagrams** (`to_inputs`/`to_outputs` —
  the rewrite-application + naive subdiagram matcher). **Consult for:** how a rewrite step / generating cell
  is applied; the matching the LICS'23 paper formalises.
- **`rewalt/strdiags.py`** (687) + **`rewalt/hasse.py`** (292) + **`rewalt/drawing.py`** (450) — string-diagram
  and Hasse-diagram rendering with **TikZ** / matplotlib backends. **Consult for:** generating the dual
  (string-diagram ↔ face-poset) pictures; TikZ export.

## Entry points
- Build shapes: `rewalt.shapes.Shape.point()`, `.atom(u, v)`, `.paste(u, v)`.
- Build a theory: `D = rewalt.DiagSet(); x = D.add('x'); a = D.add('a', x, x); m = D.add('m', a.paste(a), a)`.
- Inspect/draw: `cell.hasse(tikz=True)`, `cell.draw(tikz=True)`, `cell.input`, `cell.output`.

## Caveats
- Pure Python, research code — not optimised for scale (the ACT'22 paper is about *feasibility* /
  complexity, not throughput). Subdiagram recognition (`to_inputs`/`to_outputs`) uses an admittedly *naive*
  algorithm; the LICS'23 matching paper (`papers/higher-dimensional-subdiagram-matching/`) is the principled
  successor.
- Visualisation needs `matplotlib`; TikZ output is plain text.
