---
type: paper
key: zakhour-2026-proof-primitives
title: "Proof Primitives for Equality Saturation-Based Automated Provers"
authors: [Zakhour, Cesario, Weisenburger, Salvaneschi]
year: 2026
venue: "preprint (Univ. St. Gallen)"
url: "https://programming-group.com/assets/pdf/papers/2026_Proof-Primitives-for-Equality-Saturation-Based-Automated-Provers.pdf"
slug: proof-primitives-versioned-egraphs
summary: >
  Extends e-graph proof extraction to versioned e-graphs (a single e-graph with a
  branching version tree, each node an equivalence relation) and adds proof primitives
  for injectivity, constructor contradiction, induction, and case analysis. Implemented
  in Vegie, a lightweight inductive prover, producing smaller proofs than Lean's grind.
consult_for: >
  Extending the `ProofStep` grammar of `ehyp/core/proof.py` (injectivity, absurdity, cases) and adding
  branching `ProofForest` versions for case-split / inductive reasoning and Lean/Coq export.
---

# Proof Primitives for Equality Saturation-Based Automated Provers

**Cite as:** Zakhour et al. (2026), *Proof Primitives for Equality Saturation* · **Source:** <https://programming-group.com/assets/pdf/papers/2026_Proof-Primitives-for-Equality-Saturation-Based-Automated-Provers.pdf> · see `SOURCE.md`

## TL;DR

Extends e-graph proof extraction to **versioned e-graphs** — a single e-graph with a branching version tree, each node representing one equivalence relation. Adds proof primitives for injectivity, contradictions between constructors, induction, and case analysis. Implemented in Vegie, a lightweight inductive theorem prover for algebraic datatypes, producing smaller proofs than Lean's `grind` tactic.

## When to consult this paper

- When extending the `ProofStep` grammar of `ehyp/core/proof.py` beyond the live REFL / APPLY / CONGRUENCE / DEFINITION / TRANS ops (injectivity, case analysis, absurdity are reserved opcodes there that raise on verify)
- When implementing proof by cases or induction over e-class structures
- When working on proof export to an ITP (the e-hyp engine's Lean export is experimental) — Vegie exports proofs
- When considering whether `ProofForest` should support branching versions for case-split reasoning
- When extending `verify_proof` to handle constructor injectivity and disjoint-constructor contradictions

## Key contributions

1. **Extended proof syntax** — two new proof primitives beyond Flatt et al. 2022:
   - `injective(n, κ e1, κ e2, p)` — from `κ(e1) = κ(e2)`, infer `e1ₙ = e2ₙ` (n-th argument equality)
   - `absurd(κ1 e1, κ2 e2, p)` — from `κ1(e1) = κ2(e2)` (distinct constructors), derive anything
   - `cases h: e1 = e2 ⇒ p` — case analysis: fork into versions, one per constructor branch

2. **Versioned proof graph** — the proof graph of Flatt et al. extended with version labels `(v, l)` on edges; proofs become trees (not paths) when versions branch

3. **Version-aware shortest-path cost function** — exponential penalty `w^depth` for edges in descendant versions, `∞` for unrelated versions, Flatt-estimate for ancestor/same version

4. **Vegie** — inductive theorem prover: algebraic datatypes, pattern matching (non-overlapping), structural recursion/induction, reductio ad absurdum, case analysis

## Method

### Versioned e-graph (§2.3)

A versioned e-graph maintains:
- A single hashconsing table (shared across versions)
- A versioned union-find: edges labeled with the version `v` in which the equality holds
- A **version tree**: root = coarsest equivalence relation; descendants = finer refinements

Operations:
- `find(e, v)`: traverse union-find following only edges at version `v` or its ancestors
- `union(e1, e2, v)`: union at `v` and propagate to all descendant versions

### Extended proof syntax (Definition 3.1)

```
p ::= refl | definition | rewrite r e | congr f p | seq p
    | injective n (κ e1) (κ e2) p   | absurd (κ1 e1) (κ2 e2) p   | cases h: e1 = e2 ⇒ p
```
(`rewrite` carries the rule and its instantiation; `seq` is transitivity; `cases` binds a hypothesis `h`.)

### Proof graph traversal (§3.3)

A proof between `a` and `b` at version `v` is the shortest path in the proof graph (empty path ⇒
`refl`, otherwise `seq` of the converted edges). The edge cost depends on the edge's version `ev`:
the Flatt et al. estimate if `ev` is `v`, an ancestor, or reachable through disjoint versions;
`size(proof_graph) ^ distance(v, ev)` if `ev` is a descendant and the equality holds at every
intermediate version (else ∞); ∞ for unrelated versions.

### Conversion of edge → proof primitive

Each edge label converts to the matching primitive: `definition`, `rewrite(r, args)`, `injective`
and `absurd` (recursing on the proof of the premise equality), `congr` (recursing argument-wise);
a version-branching edge becomes `cases` over the subversions, one sub-proof per branch condition.

## Results (§5)

Case study: commutativity of Peano addition (`add_comm`).
- Lean's `grind` tactic: cannot do induction automatically; after manually supplying IH, produces proof by contradiction (classical reasoning). Total size: 1.1 KB (base) + 1.6 KB (inductive) = 2.7 KB
- Vegie's proof: **395 B** — clear inductive structure using `cases` on `?y`; induction hypothesis applied as `add_comm ?x ?z`

## Assumptions & limitations

- Theory is first-order algebraic datatypes only (no higher-order, no polymorphism beyond parametric types)
- Pattern matching must be non-overlapping (enforced syntactically — simplifies case reasoning but constrains surface language)
- Structural termination check is lexicographic decreasing — no well-founded orderings beyond structural
- The "early case study" framing signals that Vegie is a prototype; no systematic evaluation

## Open questions / things to verify

- The versioned union-find propagation to descendant versions: how does this interact with our incremental rebuild? (Rebuilding after merges in one version would need to propagate along the version tree.)
- The exponential cost `w^depth` — what is the `w` parameter? (Paper doesn't specify clearly — likely tuned empirically.)
- How does `absurd` interact with our `verify_proof`? `absurd` requires checking constructor distinctness, which is theory-specific; `verify_proof` currently rejects the reserved ABSURD op.

## Relevance to e-hyp engine

`ehyp/core/proof.py` implements the Flatt et al. 2022 proof forest (`ProofForest` + `explain()`) with the live ops REFL / APPLY / CONGRUENCE / DEFINITION / TRANS. This paper's `injective` / `absurd` / `cases` appear there only as reserved opcodes (`ProofOp.INJECTIVE` / `ABSURD` / `CASES`); they are not implemented and would need re-derivation for the string-diagram setting rather than a literal port of the datatype forms.

1. **`injective` / `absurd` primitives** — needed if algebraic-datatype theories are ever added (no module in `ehyp/theories/` has constructors). The witness would be a new `ProofStep` kind alongside CONGRUENCE.

2. **Versioned e-graph** — would enable reasoning by cases without forking the store. Under the one-store invariant the version tree would have to live inside the carrier (e.g. as a version tag on the union-find pointer) rather than as a wrapper; this is a design hypothesis.

3. **Vegie's proof export** — a worked instance of exporting e-graph proofs to a checkable term; `convert()` is the bridge from proof graph to proof term.

## References to follow up

- Versioned e-graphs: Anonymous (2026) PLDI — "Versioned E-Graphs" (reference [1] in paper; not yet public under that name)
- Dis/equality graphs: Zakhour et al. (2025) POPL — "Dis/Equality Graphs" (reference [23])
- Small proofs from congruence closure: Flatt et al. (2022) FMCAD
- Slotted e-graphs: Schneider et al. (2025) PLDI — "Slotted E-Graphs: First-Class Support for (Bound) Variables"

## File map

- `paper.pdf` — primary content (PDF, lossy equations)
- `paper.txt` — plain-text extraction of the PDF
- `SOURCE.md` — provenance
