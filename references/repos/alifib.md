---
type: repo
key: hadzihasanovic-alifib
name: alifib
title: "alifib: a programming language where a program and its execution are terms in one syntax"
authors: [Hadzihasanovic, Kavvos]
year: 2026
repo_url: "https://github.com/ahadziha/alifib"
related_papers: [hadzihasanovic-2022-data-structures-diagram-rewriting, hadzihasanovic-2023-subdiagram-matching, hadzihasanovic-2020-diagrammatic-sets-rewriting]
related_repos: [hadzihasanovic-rewalt]
fetch: "python3 scripts/fetch_references.py --repos --only alifib"
language: Rust
summary: >
  The successor to rewalt: a Rust interpreter + interactive proof assistant for directed
  higher-categorical rewriting. Types are finite directed complexes (oriented graded posets cut
  out by the molecule inductive rules); a value is a diagram; a computation is itself a diagram
  one dimension up — the (n+1)-cell witness/trace. Core: a columnar OgPoset (faces_in/out +
  cofaces_in/out as sorted IntSets), Diagram = shape + labels + paste_history, flow-graph-driven
  path-induced subgraph matching (the LICS'23 algorithm), DPO pushout rewriting, layered
  reconstruct + paste-tree pseudo-normalisation, cellular homology via Smith normal form. Units
  are deliberately absent (this guarantees no spin-in-place rewriting).
consult_for: >
  The reference, topologically-sound model of our diagram layer, by the people who founded the
  theory. The concrete data structures (oriented graded poset, molecule, diagram-as-labelled-
  shape, paste tree), the roundness/topological-soundness discipline, the subdiagram-matching
  algorithm (flow graph + path-induced match + closure/iso confirmation), DPO-by-pushout, and the
  "computation is data one dimension up" operational model where the execution trace is the
  (n+1)-diagram witness (compare our proof rows).
---

# alifib (upstream reference)

**Upstream:** https://github.com/ahadziha/alifib · **Try:** http://compose.ee/alifib ·
**Cite as:** Hadzihasanovic & Kavvos, *alifib* `[hadzihasanovic-alifib]` (building on joint work
with Diana Kessler and Clémence Chanavat; contributions from Wessel de Weijer).

The **successor to `rewalt`** (`[hadzihasanovic-rewalt]`): no longer a Python *library* for building
oriented graded posets, but a **programming language + interactive proof assistant** in Rust, built
on Hadzihasanovic's theory of directed complexes and molecules (the `papers/data-structures-…`,
`…subdiagram-matching`, `…diagrammatic-sets-rewriting` cluster). Developed under ARIA's *Safeguarded
AI* programme — *guaranteed executions* = the "computational transparency" the language sells.
License: MIT OR Apache-2.0. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only alifib` (into `references/repos/alifib/`, gitignored; pinned in `references/repos.toml`).

## The one idea (why this matters to us)
> A **computation** on *n*-dimensional data **is** itself *(n+1)*-dimensional data.

Running a program does not return a bare answer — it **builds the whole computational trace as a
higher diagram** (`assemble_proof`/`run_auto` paste the per-step (n+1)-cells into one witness; the
answer is that witness's output boundary). This is the analogue of the proof rows the e-hyp engine
records (`ehyp/core/proof.py`): a rewrite *is* data one level up.

## Architecture (Rust workspace, ~21 kLOC)

```
src/
  core/        the data structures + algorithms (the part we care about)
    ogposet.rs       Ogposet { dim, faces_in/out, cofaces_in/out: Vec<Vec<IntSet>>, normal }
                     — the oriented graded poset. extremal/maximal/is_round (the topological-
                     soundness check: input/output interiors disjoint at every dim), boundary.
    diagram.rs       Diagram { shape: Arc<Ogposet>, labels[dim][pos]: Tag, paste_history:
                     Vec<BoundaryHistory{input,output: PasteTree} }. CellData::{Zero,Boundary}.
                     boundary(Sign,k,·), paste(k,·,·), well_formed.
    complex.rs       Complex — the per-type/module elaboration env (generators+classifiers, diagrams,
                     maps, local cells). A "type" = a finite directed complex.
    matching.rs      (1150 LOC, the heart) flow-graph-driven path-induced subgraph matching +
                     closure + shape-isomorphism confirmation = the LICS'23 subdiagram-matching
                     algorithm. RulePattern, CandidateMatch, backtracking find_path_induced_matches.
    flow.rs          Fₖ(U) flow graph (Hadzihasanovic–Kessler Def 61): nodes = cells dim>k, edge
                     x→y iff Δ⁺ₖ(x)∩Δ⁻ₖ(y)≠∅. Acyclicity (topo-sort) drives layering.
    pushout.rs       Pushout{tip,inl,inr}; multi_pushout colimit — DPO rewrite application.
    paste_tree.rs    PasteTree = Leaf(Tag) | Node{dim,left,right}; pseudo_normalise (interchange
                     to canonical form), remove_units, substitute (hole-filling).
    reconstruct.rs   pre-diagram → paste tree via layered decomposition + topological sort
                     (dim≤3 single sort; dim>3 backtracking enumeration — the complexity wall).
    embeddings.rs    Embedding{dom,cod,map,inv} — injective dim-preserving map (fwd+inverse).
    partial_map.rs / map_hole.rs   structure-preserving (cellular) maps + holes (metavariables).
  interpreter/   eval.rs, diagram.rs, types.rs, binding.rs — elaborate types, check boundaries,
                 run programs. run_auto = greedy parallel saturation with a hard step limit.
  interactive/   engine.rs (RewriteEngine: steps:Vec<Diagram>, assemble_proof pastes them),
                 session.rs, fill.rs (hole-filling = interactive proof), repl/daemon/web/protocol.
  analysis/      homology.rs (cellular homology via Smith normal form + torsion witnesses;
                 see docs/HOMOLOGY.md), strdiag.rs (string-diagram layout).
  language/      lexer/parser/ast for the .ali surface syntax (see docs/GRAMMAR.md).
  aux/           IntSet (sorted Vec<usize>), BitSet, DiGraph (Kahn topo-sort), Tag{Local,Global,Hole}.
cli/ web/{server,mcp,wasm} editors/   front-ends (incl. an MCP server: `alifib mcp`).
examples/  .ali files: TRS, BinaryNat, TM, SKI, LambdaSigma, EckmannHilton, Delta_complexes,
           Monoidal/Braided/Symmetric/Bicategory, Braid, String.
docs/      CONCEPTS.md (the design rationale), GRAMMAR.md, HOMOLOGY.md, INTERACTIVE.md, TESTING.md.
legacy/ocaml/   the previous OCaml prototype (superseded by src/).
```

## Where to look for what
- **The core homoiconic data structure** (vs our columnar e-computad): `core/ogposet.rs` +
  `core/diagram.rs`. Note the contrast: alifib stores a **deep face poset with +/- orientation**
  (`faces_in/out`/`cofaces_in/out`); we store a **flat cospan/hypergraph** `(n,m,op)` row with a
  `sign` column and `(src,tgt)` wires. They are Poincaré-dual encodings.
- **Topological soundness / roundness:** `ogposet.rs::is_round` (input/output interiors disjoint at
  every dimension) + the molecule inductive rules. This is the discipline we do *not* yet enforce.
- **Matching:** `core/matching.rs` + `core/flow.rs`. The acyclic-flow-graph + path-induced match is
  their convex-match analogue; polynomial up to dim 3, the `reconstruct.rs` backtracking shows the
  dim>3 wall.
- **Computation-as-witness:** `interactive/engine.rs::assemble_proof` and
  `interpreter/diagram.rs::interpret_run_auto` — the per-step (n+1)-cells pasted into one trace.
- **The ≲/= split, concretely:** `examples/EckmannHilton.ali` — an `Equation` is `[lhs, rhs, dir, inv]`;
  `dir` is the directed witness `lhs ≲ rhs`, `inv` is `rhs ≲ lhs`, and equality = both. Compare our
  directed rows (`sign`); note the e-hyp engine's union-find labels are invertible, so directed
  saturation is not realised there.
- **Units-free design:** `docs/CONCEPTS.md` "What it leaves out, on purpose" + `paste_tree.rs::
  remove_units`. No identity cells ⇒ no spin-in-place rewriting ⇒ termination. Contrast our
  Cartesian `refl := id` rows and additive (non-terminating-by-design, saturating) loop.

## How the two differ
- **alifib's strengths:** topological soundness, the regular-molecule grammar, a whole-shape
  O(n³ log n) canonical form, matching-complexity bounds, an (∞,n)-category model.
- **The e-hyp engine's different choices:** a Python/discopy surface; doctrines that absorb some
  structural laws alifib spells out as explicit generators (see `examples/TRS.ali` — every operation
  needs hand-written `Copy_Nat`/`Discard_Nat`/Frobenius/unitor naturality cells; our `cartesian`
  doctrine + hashcons congruence absorb those, a mechanism shown sound only for the cartesian,
  coarity-1 fragment); columnar numba hot loops; and equality saturation rather than one-diagram
  directed reduction.

## Caveats
- Experimental research software; syntax/interfaces evolving. Rust, so reading is for *ideas and
  algorithms*, not drop-in code. The mathematics is in the book *Combinatorics of higher-categorical
  diagrams* (Hadzihasanovic) — the papers in `references/papers/` are the accessible entry points.
