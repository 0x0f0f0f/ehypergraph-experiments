---
title: "Categorical Equality Saturation"
marimo-version: 0.23.13
---

# Categorical Equality Saturation
### Enriched directed equality saturation on graded complexes, where wires are spiders and doctrines are algebraic enrichments of a union-find

> **Status: research draft.** This document records the design of an experimental engine. Tags such as
> [VERIFIED]/[GROUNDED] record design intent and the sources consulted, not checked proofs. Soundness is
> established only for the cartesian, coarity-1 fragment with trivial enrichment. Known issues (pointers
> into `docs/SEMANTICS.md`, *Status and known issues*, for the long form):
>
> 1. Merging each output wire separately, together with hashconsing, gives the store cartesian semantics —
>    unsound for generators with ≥2 outputs in non-cartesian doctrines (counterexample in a symmetric
>    monoidal category with `b: I→A⊗A`, `m: A⊗A→B`: `(b;m)⊗(b;m)` and `(b⊗b);π;(m⊗m)` get identified).
>    Affected here: §4.1′ (WRITE, REBUILD), §4.2 (the meta-spider).
> 2. "Directed" saturation is not realised: union-find labels are group elements, so every edge is
>    invertible and the relation is symmetric; directedness survives only in proof certificates and
>    destructive mode. Affected here: the title, the abstract, §1.1, §4.1.
> 3. The "dimension ≤ 2 ⇒ every match is convex" argument misapplies a lemma about inclusions of
>    molecules; the shipped per-rule convexity gate (`core/_convex.py::needs_convex_for_rule`) is a
>    conservative approximation. Affected here: §4.1, §4.1′ (READ), §7.
> 4. Passages that put a quantale on the union-find pointer contradict the requirement that edge labels be
>    invertible. Affected here: §1.1 (`Q`), §2.4, §4.1 (the *quantale-valued* row).
> 5. Completeness, least-fixpoint and order-independence claims are unproved once guards and canonizers are
>    on. Affected here: the abstract, §3, §4.2 (doctrine matrix).
> 6. The Lean export checks a placeholder theorem, and the live test only asserts that a boolean verdict
>    comes back (it passes even when Lean rejects the script); the certificate fold is vacuous (all recorded
>    labels are the identity). Affected here: §2.3, §4.5.
> 7. Several doctrine presentations in `ehyp/theories/` are partial (see their module docstrings).
> 8. Box-holes are matched as named constants: `functors/diagram_carrier.py::_generator_op_sym` keys a
>    `HoleBox('f', …)` on its name, so a schematic law over an arbitrary box (e.g. naturality) fires only on
>    boxes literally named `f`; wire-holes are true pattern variables. Affected here: §3.3, §4.1 (`iface`).
>
> The ⊥ e-box of `[tiurin-2024-e-hypergraphs]` is **reserved, not shipped**: the shipped additive WRITE
> joins alternatives by a union of output classes.

**Abstract.** Equality saturation `[willsey-2021-egg]` rewrites *non-destructively*: instead of
choosing one rewrite and discarding the rest, it keeps every equivalent form inside an *e-graph* and
saturates it under a rule set, then *extracts* the best representative. String-diagram rewriting
`[bonchi-2022-string-diagrams-i; bonchi-2022-string-diagrams-ii]` does the dual thing in two
dimensions: it rewrites *diagrams* — the morphisms of a monoidal category `[selinger-2011-string-diagrams-survey]`
— by double-pushout (DPO) surgery, with soundness underwritten by topology
`[hadzihasanovic-2024-book]`. These two traditions have been kept
apart: e-graphs are efficient but essentially one-dimensional (their e-classes have a single output),
and they lack the algebraic laws (associativity–commutativity, absorption, units) that make diagrammatic
reasoning tractable; diagram rewriters are algebraically rich but destructive and proof-poor.

This paper specifies **one carrier** that is both. Its central move is that a *wire is a spider* — a
degree-2 special-commutative-Frobenius node — and a spider of any arity `(n,m)` is a single **enriched
node of a generalized union-find** `[zucker-2025-omelets-onions]`. Each union-find edge carries a group
label `(σ ∈ G, v ∈ Q)`; the doctrine's *structural* laws (symmetry, phase, colour, orientation,
leg-order) are not rewrite rules but **algebraic enrichments of that label**. With the enrichment off,
the carrier is a plain e-graph; the design intent is that turning coordinates on yields proof
production, cost-directed extraction (as an overlay beside the union-find) and the doctrines of
Selinger's survey — *one loop, never branching on a doctrine name*. Directed saturation and several
doctrine presentations are not yet realised (known issues 2 and 7). We give the data structure, the algorithm (READ / WRITE / REBUILD as a limit, a colimit,
and a coequalizer whose least fixpoint is the saturated e-graph `[suciu-2025-semantic-foundations-eqsat]`),
the doctrine × enrichment matrix, the homoiconic reading of the store as *program, datum, and proof at
once*, and worked examples in discopy `[defelice-2020-discopy]`.

```python {.marimo}
import marimo as mo
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import discopy.frobenius as fr
import discopy.quantum.zx as zx
from discopy import monoidal, rigid
```

```python {.marimo}
# Shared, read-only diagram vocabulary used by the figures below.
# (Defined once here; figure cells only READ these names and build local `_`-diagrams.)
X = fr.Ty("X")                          # a single wire sort
W = zx.PRO(1)                           # one ZX qubit wire

def show(d, w=3.2, h=2.0):
    """Render a discopy diagram and return the current axes for marimo to display."""
    plt.close("all")
    d.draw(show=False, figsize=(w, h))
    return plt.gca()
```

---

## 1. Context

### 1.0 The two traditions

A **string diagram** is a picture of a morphism in a monoidal category: boxes are generators, wires are
objects, horizontal juxtaposition is the tensor `⊗`, vertical stacking is composition `;`. Selinger's
survey `[selinger-2011-string-diagrams-survey]` organises the *doctrines* — symmetric, braided, compact
closed, rigid, pivotal, traced, hypergraph/Frobenius — as a hierarchy of what structure the category
*supplies*, hence which diagram deformations are *sound* (a gentle modern introduction is
`[piedeleu-zanasi-2023-string-diagrams-intro]`). **discopy** `[defelice-2020-discopy; discopy]`
is a Python library that makes these diagrams first-class values; it is the *syntax surface* of this
project. But discopy has no engine: it can *build* and *draw* a diagram, and check equality up to the
strict monoidal laws, but it cannot *rewrite* a diagram by a theory, cannot *saturate* under a rule set,
and cannot *produce a proof* that two diagrams are equal. A prior equality-saturation engine for terms,
`Metatheory.jl` `[cheli-2021-metatheory-jl]`, and category-theoretic rewriting frameworks such as Catlab
`[brown-2021-computational-category-theoretic-rewriting]`, are the closest predecessors on the two sides.

**Equality saturation** is the missing engine, but from the other side of the fence. Introduced for term
rewriting by egg `[willsey-2021-egg]` and generalised to a Datalog-with-equality by egglog
`[zhang-2023-egglog]`, it stores a whole congruence-closed set of equivalent terms in an **e-graph**
(e-nodes grouped into **e-classes** by a union-find), fires rewrite rules *additively* (never deleting
the left-hand side), rebuilds the congruence, and repeats to a fixpoint. Then a cost model **extracts**
the cheapest representative. This defeats the *phase-ordering problem* of destructive rewriting — you
never have to commit to a rewrite before you know it was worth it. Its semantic foundations are now
precise: saturation is the least fixpoint of an immediate-consequence operator, equal to the *chase* and
to a *free model* `[suciu-2025-semantic-foundations-eqsat; meyers-2022-left-kan-chase]`.

The bridge between them is the observation that a rewrite is a **DPO step** and an e-class merge is a
**pushout**: Tiurin, Barrett, Ghica and Hu's *equivalence hypergraphs* `[tiurin-2024-e-hypergraphs]`
make the e-graph's `+` (the join of two equivalent diagrams) a `⊥`-labelled hyperedge in a *monoidal*
e-graph, rewritten by DPO-with-interface (EDPOI); Biondo, Castelnovo and Gadducci show e-graphs are an
*adhesive* category `[biondo-2025-eggs-adhesive]`, so the whole DPO theory `[baldan-2024-left-linear-rewriting-adhesive]`
applies. This paper takes that bridge as a starting point and asks: *what is the smallest carrier on
which both engines are the same engine?*

### 1.1 Notation, symbols, definitions

The reader is assumed to know neither the e-graph literature nor the string-diagram literature in full;
the following is the working vocabulary. A *Rosetta* dictionary across the neighbouring fields follows in
§1.2.

| symbol | reading |
| --- | --- |
| `•`, wire, `0`-cell | an **object/sort**; a value's type. A bare wire is a *degree-2 spider*. |
| box, cell, `ℓ`-diagram | a **generator** or a sub-diagram at grade `ℓ`; an e-node. |
| `a ⤳ b`, Hom-arrow | a **directed step / rewrite / proof edge** — the `(ℓ+1)`-cell relating `a` to `b`. |
| `+` | the **join** of equivalent diagrams (e-class merge); idempotent when proofs are off. |
| `≲` | the **directed** version of `+` (the sign is kept): "rewrites to". |
| `∂⁻x, ∂⁺x` | the **input** and **output** boundary (faces) of a cell `x`. |
| `(n,m)` spider | a node with `n` input and `m` output legs; a special-commutative-Frobenius generator. |
| `Z(n,m,α)`, `X(n,m,α)` | a green / red ZX spider with `n+m` legs and phase `α` `[vandewetering-2020-zx-calculus]`. |
| `G` | the **sign / variance group** carried on a union-find edge (`TRIVIAL`, `ℤ/2`, `Bₙ`, …). coordinate `σ`. |
| `Q` | the **value group / quantale** carried on a union-find edge (phase, cost, rank). coordinate `v`. |
| `G_wire` | the **leg-symmetry group** of an operator (`1`, `Zₙ`, `Sₙ`, `Bₙ`) — how its legs may be permuted. |
| `W` | the **supply**: which structural generators (copy, discard, cup/cap, spider) the doctrine provides `[fong-spivak]`. |
| `h` | the **truncation** dial: `h = −1` proof-irrelevant (e-graph); `h ≥ 0` proof-relevant (keep witnesses). |
| `canon(x)` | **find**: the class representative of `x`, together with the accumulated `(σ, v)` along the path. |
| `assert_eq(a,b,σ,v)` | **union**: assert `a = σ·b` with value `v`, composing the labels. |
| `intern ⌜d⌝` | hash-cons a diagram into the store, sharing existing sub-cells. |
| doctrine | the **coherent normal form** of a presentation of structural generators + laws (§3.3, §4.2). |
| tier | the complexity/topology class of a doctrine: **SAFE ⊂ AMBER ⊂ RED ⊂ OUT** (§4.2). |

**Convention.** A cell is stored as an integer row; wires are integers; a "diagram" is a set of rows
plus the union-find over its wires. Nothing in the carrier is a Python object on the hot path — the whole
system is integer arrays and a labelled union-find (§4).

### 1.2 What each side lacks

**What discopy (and string-diagram tooling) lacks.** A *dynamics*. discopy models the *statics* — the
free monoidal category on a signature, drawn faithfully — but a theory (a set of equations, e.g. the ZX
rules or the Frobenius laws) is inert: there is no operator that closes a diagram under a theory, no
proof object witnessing an equality, no extraction of a normal form, and no cost model. Rewriting tools
that do exist (chyp `[chyp]`, homotopy.io, Globular) are *destructive* and *interactive*: each rewrite
is picked by hand, and a bad early choice cannot be undone without backtracking.

**What equality saturation lacks.** Four things, each of which the categorical setting can supply.

1. **Algebraic absorption.** egg matches rules *syntactically*. Associativity–commutativity (AC), unit
   laws, and absorption (`x ∨ x = x`) must be encoded as *rewrite rules that fire*, blowing the e-graph
   up (`2ⁿ−1` e-classes for an `n`-ary AC operator `[delmas-2026-semi-persistent-egraph]`). The categorical
   move is to *absorb* the structural law into the carrier's canonical form — a spider is cocommutative
   *by construction*, so its legs are a multiset with no firings `[zucker-2025-omelets-onions]`.
2. **Coarity > 1.** An e-class has *one* output — egg is a calculus of **coarity-1** terms. A spider,
   a tensor, a quantum gate all have *many* outputs; there is no faithful term encoding. The e-hypergraph
   `[tiurin-2024-e-hypergraphs]` fixes the *data* but not the *identity*: we want a spider itself to be
   an e-class (§4).
3. **One-dimensional inefficiency.** For the monoidal (2-D) case the relevant matcher is a *convex
   sub-diagram* match, not a tree match; the relational e-matcher `[zhang-2022-relational-e-matching]`
   and worst-case-optimal joins `[wang-2023-free-join]` are the right tool, but the eqsat
   literature applies them to terms.
4. **Category-theoretic integration & formal proof.** No standard e-graph tool speaks *doctrine*: it
   cannot be told "these generators form a compact-closed category, so yanking is sound." And while
   `explain` `[flatt-2022-small-proofs-congruence]` produces a proof, it is not exported to a proof
   assistant. We want proofs checkable in Lean/mathlib `[mathlib4; rossel-2026-pen-paper-eqsat-lean]`
   and a proof-primitive account `[zakhour-2026-proof-primitives]`.

The **Rosetta table** below is the dictionary; every row is the *same* object named in each school. It is
used throughout as the reference for the correspondences the rest of the paper makes precise. A cell
marked **≅** is an *isomorphism* proved in a cited source; **≈** is a reasoned analogy. The impulse to
read one structure across many fields is Baez–Stay's Rosetta stone `[baez-2009-rosetta-stone]`.

| this carrier | equality saturation `[suciu-2025-semantic-foundations-eqsat]` | string diagrams `[hadzihasanovic-2024-book; bonchi-2022-string-diagrams-ii]` | directed type theory `[chu-north-2026-twisted-type-theory]` | logic / λ |
| --- | --- | --- | --- | --- |
| store `G` (graded directed complex) | the e-graph | a hierarchical hypergraph / `Mol(P)` | a context Γ / a category | a sequent database / term-graph |
| wire / `0`-cell | a sort | an object of the PROP | a base type | a type / atom |
| cell / `ℓ`-diagram | an e-node | an `ℓ`-cell of a molecule | a term `a : A` | a (sub)term / formula |
| **Hom-arrow `a ⤳ b`** | a rewrite `l → r` | a rewrite `2`-cell | `Hom_A(a,b)`, `a:Aᵒᵖ,b:A` **≅** | reduction `a →β b` / entailment `a ⊢ b` |
| `+` (idempotent join) | e-class merge | the `+` `⊥`-e-box `[tiurin-2024-e-hypergraphs]` | `Id`-type (on `Set`) **≅** | `=` / bi-entailment |
| directed `≲` (sign kept) | (not kept) | semilattice `≲` | un-truncated `Hom` **≅** | one-step `→` / one-way `⊢` |
| rule `L ⤳ R` | a rewrite rule | a rewrite `2`-cell `[guiraud-2023-polygraphs-book]` | a typed Hom-family | an inference rule |
| hole / interface `K` | a pattern variable | the DPO interface `K` `[bonchi-2022-string-diagrams-ii]` | a free variable | a metavariable / eigenvariable |
| theory `T` (grade `ℓ+2`) | the rule set / Datalog program | a presentation / `3`-polygraph `[guiraud-2023-polygraphs-book]` | a signature | an axiom set |
| enrichment `E = (G, h, Q, add, W)` | the implicit "mode" | the categorical enrichment base | truncation / variance | the structural-rule regime |

```python {.marimo}
# Fig 1. A string diagram is a picture of a morphism. Here a small Frobenius web:
# comultiply, then multiply in two places — the kind of object this engine rewrites.
_web = (fr.Spider(1, 2, X) @ fr.Id(X)) >> (fr.Id(X) @ fr.Spider(2, 1, X))
show(_web, 3.6, 2.2)
```

---

## 2. Equality saturation, precisely

### 2.1 The classical algorithm

Fix a set of rewrite rules `R`. An e-graph `G` is a set of e-nodes (an operator applied to child
e-classes) partitioned into e-classes by a union-find. The saturation loop is three operators, run to a
fixpoint (or until *fuel* runs out):

```
saturate(G, R):
    repeat until fixpoint or out of fuel:
        matches = [ (r, σ) for r in R for σ in ematch(r.lhs, G) ]   # READ
        for (r, σ) in matches:                                       # WRITE (additive)
            add σ·r.rhs to G ; union( out(σ·r.lhs), out(σ·r.rhs) )
        rebuild(G)                                                   # REBUILD (congruence closure)
```

- **READ / e-matching** finds every substitution `σ` making `r`'s left-hand side a sub-term of `G`. It
  is a *query*: it observes `G`, it does not change it.
- **WRITE** is **additive** — it adds the right-hand side and *merges* it with the matched left-hand
  side; it never deletes. This is what buys non-destructiveness: both forms coexist in one e-class.
- **REBUILD** restores the *congruence*: if `a = a'` and `b = b'` then `f(a,b) = f(a',b')`. It is the
  union-find closure, run until no two e-nodes are congruent-but-unmerged.

Destructive DPO rewriting `[zhang-2025-destructive-egraph-rewrites]` is the special case `WRITE ; REBUILD ; garbage-collect` where the left-hand
side is deleted by taking a pushout complement — semantically invisible up to `=`, and used only when a
doctrine wants *reduction to a normal form* rather than saturation. Additive rewriting is the general
case, and it is exactly Tiurin–Ghica's **EDPOI**: the join `f + g` is realised by a `⊥`-labelled
hyperedge whose children sit in distinct *consistency classes*, and a rewrite is a DPO-with-interface
step on extended cospans `L ← K → R` with a **convex, down-closed** match — sound *and complete* for
enriched-morphism equality `[tiurin-2024-e-hypergraphs]`.

### 2.2 egglog: Datalog and relational e-matching

egglog `[zhang-2023-egglog]` recognises that the READ step *is a conjunctive query* — a view with a long
lineage in the string-diagram setting too `[bonchi-2018-graphical-conjunctive-queries]` — and the WRITE+REBUILD
steps *are the Datalog immediate-consequence operator with equality*. A rule LHS is a conjunction of
atoms joined on shared variables; e-matching over the e-graph's relational encoding is then a database
join, and worst-case-optimal join algorithms `[wang-2023-free-join; zhang-2022-relational-e-matching]`
apply directly. This is the same insight this paper leans on for the *2-D* matcher: matching a diagram
pattern is a conjunctive query over the columnar `src`/`tgt` tables, joined on shared wires (§4, §3.5 of
the semantics). The chase / left-Kan-extension reading `[meyers-2022-left-kan-chase; lyon-2023-proof-theory-chase]`
makes the fixpoint a *free model*.

### 2.3 Proof production, and the computability picture

With `explain` turned on, egg keeps a *proof forest* — a separate union-find with **no path
compression**, because *the tree is the proof* — and reads off a small proof by a congruence-closure
argument `[flatt-2022-small-proofs-congruence]`. This is the feature the categorical setting must
preserve and extend: a proof step should carry *which rule*, *which direction*, and (here) *which group
element* `(σ,v)`, so it can be replayed store-free and exported to Lean `[rossel-2026-pen-paper-eqsat-lean;
zakhour-2026-proof-primitives]`.

Saturation is *general computation*, so its cost is a genuine complexity/computability statement
`[suciu-2025-semantic-foundations-eqsat]`:

| question | class |
| --- | --- |
| congruence closure on acyclic terms | **PTIME** (near-linear) |
| a rule set with no fresh right-hand-side variables (variable-preserving) | **PTIME** if weakly-term-acyclic `[suciu-2025-semantic-foundations-eqsat]` |
| convex diagram match, general (drop monogamy) | **NP-hard** (sub-hypergraph iso) `[bonchi-2022-string-diagrams-i]` |
| does saturation of a given theory halt? | **R.E.-complete** (halting) |
| does it halt on all inputs? | **Π₂-complete** (universal halting) |

That saturation is genuinely a model of computation is the content of the monoidal-computer program
`[pavlovic-2013-monoidal-computer-i]`, and the self-reference at its top is Lawvere's fixed-point
theorem `[lawvere-1969-diagonal-ccc]`. The dividing line is **cut**: a rule whose RHS introduces a *fresh* wire (a `∃`-witness, a *trigger* in
the chase) is where new objects — and undecidability — enter, exactly as unrestricted cut breaks
proof-search termination `[lyon-2023-proof-theory-chase]` and Lafont's interaction combinators become
Turing-complete `[lafont-1997-interaction-combinators]`.

### 2.4 Scheduling and differentiability (open)

*Which* matches to fire, and in what order, is the **scheduling** problem. Foresight
`[vandercruysse-2026-parallel-customizable-eqsat; foresight]` makes matching parallel and customizable; SmoothE
`[cai-smoothe-asplos-2025]` makes *extraction* differentiable so a neural policy can be trained. Framing
scheduling as a *quantale weight `v ∈ Q` on the rule* (a `[0,1]` mask that reweights, rather than
recompiles, which rules fire) is the natural home for a learned scheduler in this carrier; a full neural
scheduler is left open (§7). Related levers are incremental re-saturation `[soi-2025-incremental-equality-saturation]`
and sketch-guided search `[koehler-2021-equality-saturation-graph-rewriting]`.

### 2.5 Extraction

**Extraction** reads a single best diagram out of the saturated e-graph under a cost model — a min-cost
section of the e-class → e-node choice. Optimal extraction is NP-hard in general but has strong exact and
heuristic solvers `[yin-2025-e-boost-extraction; sun-2024-egraphs-as-circuits]`. In the categorical
setting extraction is *quantale-enriched*: the cost lives in `Q`, and — pointed at *proof* cells instead
of *data* cells — the same operator reads off the *smallest proof* (§4.4).

```python {.marimo}
# Fig 2. Additive rewriting: spider fusion Z(2,1);Z(1,2) ⤳ Z(2,2). WRITE adds the RHS
# and merges it with the LHS; both live in one e-class. (LHS shown; RHS is the single node.)
_lhs = zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5)
show(_lhs, 3.2, 2.2)
```

---

## 3. Categorical equality saturation — what we want (before the data structure)

Before committing to a representation, we say *what the engine is*, algebraically. The thesis is a
**categorification of the fixpoint semantics of equality saturation**: the classical loop of §2.1 is a
composite of three standard categorical operations on a category `ECom_E` of *enriched graded directed
complexes* (objects = stores; morphisms = label- and enrichment-preserving maps), and saturation is the
least fixpoint of that composite. Naming the operations makes the three schools — eqsat/databases,
string diagrams, type theory — each recognise the same machine, and makes precise what changes when we
move from coarity-1 terms to `(n,m)` diagrams.

The analogies that guide the design:

- an **e-class** is an *object up to the theory*; a **spider** is such an object with many legs — so
  a spider *is* an e-class, once the e-class is allowed coarity > 1 (§4);
- **congruence closure** is a *coequalizer* (a quotient), so REBUILD is a reflective localization;
- **firing a rule** is a *pushout* (glue the RHS along the matched interface), so WRITE is a colimit;
- **e-matching** is a *hom-functor* `Hom(L, −)` (a limit / pullback of frames on shared wires), so READ
  is a conjunctive query;
- **saturation** is the *least fixpoint* of `REBUILD ∘ WRITE ∘ READ`, which
  `[suciu-2025-semantic-foundations-eqsat]` proves equals the chase and the free model.

### 3.1 The complete algebraic table of operations (no data structure yet)

Each row is an operator on `ECom_E`; `L_r, R_r` are the two sides of rule `r`. The point is that the loop
is a *composite of named categorical operations*, so its properties (a least fixpoint exists by
Knaster–Tarski; it is a closure when `+` is idempotent; it is reached in polynomially many rounds when
the rules are weakly-term-acyclic) follow from the shape of the operators, not from the code.

| operator | algebraic signature | categorical nature | what it computes | eqsat | chase / DB | logic |
| --- | --- | --- | --- | --- | --- | --- |
| `intern ⌜d⌝` | `Diagram → ECom_E` | coproduct injection (free extension) | add a diagram as cells, sharing sub-cells | add e-node | add a fact | assume |
| **READ** `match_r` | `ECom_E → 𝒫_fin(Subst)` | hom-functor `Hom(L_r,−)`, a **limit** (pullback on shared wires) | the finite set of legal substitutions `σ` — a conjunctive query | e-matching | trigger search | find premises |
| **WRITE** `T_R` | `ECom_E → ECom_E`, `G ↦ G ⊎ ⊕_{(r,σ)} σ·R_r` | a **colimit** (pushout per match, then the join `+`); inflationary, monotone | fire every match, glue in each RHS, join outputs (additive) | apply+insert | chase step `s(ρ)` | `∃`-intro |
| **REBUILD** `CC` | `ECom_E → ECom_E`, idempotent | a **coequalizer / reflective localization** | merge all congruent cells (the enriched-UF closure) | rebuild | merge nulls | structural id. |
| `ICO_R` | `CC ∘ T_R` | a monotone inflationary **endofunctor** | one full round: fire+insert, then re-canonicalise | one round | one chase step | one search round |
| **lfp** `(−)★` | `G★ = ⊔_{i≥0} ICO_R^i(G)` | the **least fixed point** = colimit of the ω-chain | saturate to the fixpoint (the universal model) | equality saturation | the chase `Ch_∞` | saturated sequent |
| **meta-saturation** | `(−)★` applied to the *rule* cells `𝔖` | the lfp one grade up | rewrite the theory by its own rules to coherent normal form | self-optimise rules | normalise the program | cut-elimination on the theory |
| `equiv(a,b)` | `ECom_E → 𝔹`, `canon(a)=canon(b)` in `G★` | equality in the free model | "are `a,b` provably equal under `R`?" | e-class check | certain answer | `⊢ a=b` |

**Reading it.** READ is a *probe* (a limit; observes, does not change `G`); WRITE is a *free extension*
(a colimit; only adds); REBUILD is a *quotient* (a localization; only identifies). Their composite
`ICO = CC ∘ T_R` is one round, and **saturation is literally the least fixed point of that endofunctor** —
which `[suciu-2025-semantic-foundations-eqsat]` proves equals the chase, the free model, and a left Kan
extension `[meyers-2022-left-kan-chase]`. Because `step = REBUILD ∘ WRITE ∘ READ` *factors*, each factor
can be varied independently — READ parallelises (it is side-effect-free); WRITE alone is a speculative
free extension (expand many rounds, prune later); REBUILD alone is a compaction/GC. This factorisation is
where new engines live, and it is invisible in the usual pseudocode.

### 3.2 Proof production — what we will want

When proofs are on (§4.4), WRITE records the fired step *as another cell of the same store*: the union
edge it introduces is labelled with the rule, the direction, and the group element `(σ, v)` it asserts,
so that edge **is** the proof step `L ⤳ R`. A proof of `a = b` is then a path in the store; extraction
over *proof* cells reads off a smallest such path — a cut-free, independently checkable certificate
`[flatt-2022-small-proofs-congruence; zakhour-2026-proof-primitives]`. A merge caused by an
*analysis* (an absorbed structural law, e.g. spider fusion) is **not** a bare congruence step: it carries
a `(σ,v)` certificate and can be *expanded* into a finer sub-proof (**Enrichment Descent**, §4.5, §7) —
aimed at the documented gap that egg does not prove analysis-driven merges.

### 3.3 DPO string-diagram rewriting — what each doctrine says about connectivity

A rewrite of diagrams is a **double-pushout** step: a rule is a span `L ← K → R` (the interface `K` is
the *hole* — the wires the pattern shares with its context), a match is a mono `L ↪ G`, and the rewrite
takes two pushouts to replace `L` by `R` `[bonchi-2022-string-diagrams-i; bonchi-2022-string-diagrams-ii]`.
Two *orthogonal* properties of the doctrine govern soundness and cost:

- **Monogamy** — each wire has at most one producer and one consumer. *With* monogamy, diagrams are
  monogamous-acyclic cospans and matching is tractable; *dropping* it (the **Frobenius**/hypergraph case)
  makes a wire branch arbitrarily, and matching becomes sub-hypergraph isomorphism (NP-hard)
  `[bonchi-2022-string-diagrams-i]`. Dropping monogamy is exactly *making every wire a spider*.
- **Crossing-involutivity** `σ² = id` — whether a swap is its own inverse. *With* it the doctrine is
  symmetric and lives in 2-D; *without* it (the **braided** case) crossings are self-referential, the
  diagrams are 3-D tangles, and equality is unknot-hard `[delpeuch-2022-braided-word-problem]`.

So "which composites are legal" is a property of the *connectivity* a doctrine supplies — and the thesis
of §4 is that this connectivity is exactly an **algebraic enrichment of the union-find**: monogamy vs
Frobenius is whether a wire is a spider; `σ²=id` vs not is the group `G`; leg-order is the group
`G_wire`; phase/orientation is `Q`. The doctrine is not a flag — it is a point in `(G, Q, G_wire, W)`.

```python {.marimo}
# Fig 3. A DPO rule as a span L ← K → R: the Frobenius (co)associativity law, both
# sides sharing the boundary interface K (the three dangling wires). LHS drawn.
_assoc_lhs = (fr.Spider(1, 2, X) @ fr.Id(X)) >> (fr.Id(X) @ fr.Spider(2, 1, X))
show(_assoc_lhs, 3.6, 2.2)
```

---

## 4. The data structure: the carrier

We now give the representation. It is deliberately small: **cell columns + an enriched union-find + one
derived hash-cons index**, and nothing else. The design constraint is that *with the enrichment switched
off, the carrier is byte-for-byte a plain e-graph* — the categorical power is paid for only when used.

### 4.1 Clean definition

**The shape.** A diagram is a finite **oriented graded poset**: cells are stratified by dimension (grade)
`ℓ` — `0` = wire/object, `1` = box, `2` = rule/step, `3` = theory — and each covering relation is signed
`{+,−}`, splitting the faces of a cell into an *input* boundary `∂⁻` and an *output* boundary `∂⁺`
`[hadzihasanovic-2024-book; hadzihasanovic-2020-diagrammatic-sets-rewriting]`
(the signed incidence is `rewalt`'s `as_chain` `[hadzihasanovic-rewalt]`). Maintaining *oriented thinness* (a
local diamond condition) makes the signed incidence a genuine chain complex `∂∂ = 0`, which is what lets
structural laws be *absorbed into the object* rather than checked as predicates.

**The columnar store.** The complex is held as a struct-of-arrays of `int64`, one row per cell, sharded
by `(grade ℓ, arity n, coarity m, op)` for vectorised, allocation-free batch operations:

```
ROW (one cell):
  edge   : int64        stable cell id
  src    : int64[n]     input boundary  — ids of (ℓ−1)-cells   (∂⁻)
  tgt    : int64[m]     output boundary — ids of (ℓ−1)-cells   (∂⁺)
  grade  : ℓ            dimension level (0 wire, 1 box, 2 rule, 3 theory, …)
  iface  : bitmask      which boundary ports are HOLES (open interface = pattern variables = DPO K)
  parent : int64        enclosing functorial box (binder / scope); −1 = top level
```

Two departures from a flat box↔wire hypergraph, both forced: `src`/`tgt` point one grade *down to cells*
(so a box's boundary is a list of `(ℓ−1)`-cells, whose boundaries are `(ℓ−2)`-cells, …), which is the
*depth* that lets structural laws be absorbed; and `iface` marks *holes* — an open sub-boundary is
exactly the interface `K` of a DPO span `L ← K → R` `[bonchi-2022-string-diagrams-ii]`.

**The equality authority: an enriched, generalized union-find.** Equality of wires and cells lives in a
generalized union-find with Zucker's abstract interface `[zucker-2025-omelets-onions]`:

```
fresh()                -> eid
canon(x)   = find(x)   -> (rep, accumulated σ ∈ G, accumulated v ∈ Q)     # carrying the enrichment
assert_eq(a, b, σ, v)  = union, composing the labels along the merged pointer
eq(a, b)               -> bool
```

The label `(σ, v)` rides **on the parent-pointer array itself** — `σ` is one `int` column, `v` one
column, *parallel to* `parent`. `find(x)` composes the label to the root as it walks (XOR for `G = ℤ/2`,
add for `G = ℤ`, `⊗` for the quantale `Q`); path compression folds the accumulated label, exactly as
classical **weighted / labelled union-find** does — near-inverse-Ackermann, the same asymptotics as a
plain UF. When the enrichment is off (`σ ≡ +1`, `v ≡ unit`) the columns are constant and the arithmetic
is the identity, so the hot loop *is* the plain union-find. The efficiency argument is that
**the enrichment is two integer columns and a fold during `find`; no side index, no per-node object**
`[zucker-2025-omelets-onions]`.

The interface has a ladder of instances, each a *different engine on the same pointers*:

| instance of the UF | label algebra | what it gives you |
| --- | --- | --- |
| plain | none | an ordinary e-graph (Cartesian / coarity-1 base case) |
| group-labeled | `σ ∈ G` (e.g. `ℤ/2` = one sign bit / pointer) | sign/colour twists + a proof orientation; not directed rewriting, since group labels are invertible (known issue 2) |
| category-labeled | a **category** (`id`/`compose` required, `inverse` optional) | the *directed, non-invertible* cases: planar / braided legs, boundary maps `[zucker-2025-omelets-onions]` |
| quantale-valued | `v ∈ Q` accumulated by `⊗` | cost / probability / scheduling — design only: a quantale has no inverses, so the shipped `Q_uf` is a group and cost quantales live beside the union-find (known issue 4) |
| semantic-e-id | a theory canonizer (AC = sorted multiset; linear = row-echelon) | AC / linear / "modulo theory" absorbed into `find` |

> *Plain UF ⇒ an e-graph. Put a sign group on it ⇒ sign/colour twists with a proof orientation. Put a
> theory canonizer on it ⇒ AC/linear "modulo theory". These are the **same** interface with a richer
> label `E`; cost and scheduling quantales sit beside it, not on it.*

The general form deserves emphasis, because it is what lets *non-symmetric* doctrines in: the edge label
need only come from a **category** — `identity` and `compose` are required, but `inverse` is used *only*
to flip leaf↔root, so a groupoid suffices for symmetric equality and a plain category/monoid handles the
directed, non-invertible cases (planar legs, coarity>1 boundary maps). Beyond a group, `assert_eq` may
*mint a fresh class at the labels' meet* — which is a **pushout**, the *same* operation as the
adhesive/DPO pushout on the topological side `[zucker-2025-omelets-onions; biondo-2025-eggs-adhesive]`.
This coincidence — the union-find's fresh-class-at-meet *is* the diagram rewriter's pushout — is where
the algebraic and topological sides of the carrier meet.

**Proofs on / proofs off.** A single dial `h` selects the reading. With `h = −1` the join `+` is
idempotent (`f + f = f`), the sign is ignored (symmetric merge), and no witnesses are kept: the carrier
is a proof-irrelevant e-graph. With `h ≥ 0` the sign is kept (directed `≲`), and every WRITE records its
step as a cell: the carrier is proof-relevant. This is not a metalevel switch — because `+`'s laws
(associativity, idempotence) are themselves *rewrite rules* in the EDPOI model `[tiurin-2024-e-hypergraphs]`,
toggling `h` is literally *including or excluding the rule `f + f ⤳ f`*. Turning `h` off costs nothing:
the proof forest is simply not allocated.

**The role of dimensions.** The grade `ℓ` is what unifies data, rules, and proofs. Grade-`ℓ` cells are
the *datum*; grade-`(ℓ+1)` cells are *steps/rules*; a *theory* is a grade-`(ℓ+2)` object whose cells are
the grade-`(ℓ+1)` rules. Because a rule is *just a higher cell*, the same store holds the program, the
data, and the proof (§4.4). And dimension is where *soundness* and *cost* live. A diagram rewrite must
match a **convex** (path-induced) sub-diagram `[hadzihasanovic-2024-book]`; the shipped matcher runs the
convexity test behind a conservative per-rule gate (`core/_convex.py::needs_convex_for_rule`: every rule
at RED/OUT, AMBER rules whose LHS is not strongly connected, never at SAFE). No dimension bound makes the
test unnecessary (known issue 3). Hardness also lives in monogamy (Frobenius, NP-hard) and
crossing-involutivity (braided, unknot-hard), §4.2. The topologically
sound account of matching and its data structures is `[hadzihasanovic-2022-data-structures-diagram-rewriting;
hadzihasanovic-2023-subdiagram-matching]`; the columnar, data-parallel treatment of diagrams is
`[wilson-2023-data-parallel-string-diagrams]`.

#### 4.1.1 Worked example (deferred)

*A fully worked example diagram — carried through intern / READ / WRITE / REBUILD with the actual
integer rows and union-find labels — is deferred to a later revision. The algebra it must satisfy is
fixed by the operator table of §4.1′ below; the example is an
instance, not a new definition.*

### 4.1′ The semantics of the algorithm — the operator table *on the carrier*

§3.1 gave the operators abstractly. Here is the *same* table as concrete actions on the integer arrays,
so the semantics is unambiguous. This is the specification an implementer follows.

| operator | concrete action on the columnar store + enriched UF |
| --- | --- |
| `intern ⌜d⌝` | hash-cons: look up `(op, canon(src))` in the derived INDEX; if absent, append a row and return its `edge`; else return the found `edge`. Sub-cells shared automatically. |
| **READ** `match_r` | group `CELLS` by `(grade, op)` into per-shape frames; **join** them on shared wire-columns (a conjunctive query); each solution is a substitution `σ`. Matches of rules that need it then pass the convexity gate (`core/_convex.py`). |
| **WRITE** `T_R` | for each `(r, σ)`: `intern` the RHS `σ·R_r` (fresh holes ⇒ fresh ids); then `assert_eq(out(σ·L_r), out(σ·R_r), σ=+1, v=E.value(r))` — the `+` edge. If `h ≥ 0`, also append a grade-`(ℓ+1)` proof cell. |
| **REBUILD** `CC` | group `CELLS` by `(op, canon(src))` where `canon` is the enriched-UF `find`; union rows with equal canonical signature; repeat until no change. Cocommutative outputs compared as a multiset. |
| `canon(x)` | pointer-chase to the root, folding `σ` (XOR/add) and `v` (`⊗`) along the way; path-compress. |
| `assert_eq(a,b,σ,v)` | link the two roots; store `(σ,v)` on the new pointer so `canon` recovers `a = σ·b`. If `a` and `b` already share a root the call is a silent no-op: a conflicting label is not detected. Cross-colour distinctness rests on `equiv` comparing labels as well as roots, and on the matcher's label guards. |
| `equiv(a,b)` | `canon(a) == canon(b)` (root *and* the accumulated `(σ,v)` label): distinguishes `a ≡ b` from `a ≡_σ b`. |
| `extract` | min-cost section over the e-class→e-node choice, cost accumulated in `Q`; over *proof* cells, the min-cost proof path. |

The **e-box** — rows with `op = ⊥` tagged by consistency class — would be the only addition, and it would
again be just rows: it realises the *nondeterministic* `+` (two genuinely-parallel alternatives kept
distinct) `[tiurin-2024-e-hypergraphs]`. It is **reserved and not shipped**: the shipped store is
`CELLS + enriched UF + derived hash-cons index`, and the additive WRITE joins alternatives by a union of
their output classes, which keeps them apart only on the cartesian / coarity-1 fragment. Every operator is
an integer-array operation — no per-node objects, no second store, no second union-find.

```python {.marimo}
# Fig 4. A wire IS a degree-2 spider, and a phaseless (1,1) spider IS a wire.
# Left: the bare identity wire. Right: the (1,1) spider that equals it.
_wire = fr.Id(X)
show(_wire, 1.6, 2.0)
```

```python {.marimo}
# Fig 5. Fusion = node-merge. Z(2,1);Z(1,2) and the single Z(2,2) are ONE enriched
# node: same external legs, phase 0.25+0.5 = 0.75 accumulated on the value coordinate v.
_fused = zx.Z(2, 2, 0.75)
show(_fused, 2.6, 2.0)
```

### 4.2 Comparisons, and the meta-spider

The carrier sits at the confluence of several representations; the point of the comparison is to locate
the *one new idea* — that a wire is always a spider on an enriched union-find — against each neighbour.

| representation | what it is | how this carrier differs |
| --- | --- | --- |
| e-graph `[willsey-2021-egg]` | e-nodes + e-classes + union-find; **coarity 1** | egg's e-class *is* the single output wire; we have **many** output wires per node, so the "e-class id" generalises to an `(n,m)` node |
| e-hypergraph `[tiurin-2024-e-hypergraphs]` | monoidal e-graph; `+` as a `⊥`-hyperedge; DPO | fixes the *data* (coarity>1) but keeps `+` as a functorial box; we make the *identity* algebraic — the wire is a spider, fusion is a UF union — and drop the separate `+` box |
| combinatorial map / rotation system | darts + `α`-involution + faces | a *view* of our rows, not a separate structure: a row is already a ranked vertex (op + ordered incidence + `(σ,v)`) |
| polygraph / computad `[guiraud-2023-polygraphs-book]` | generators-and-relations for `n`-categories | our grade tower *is* a polygraph presentation; meta-saturation is Squier/Tietze coherence; a doctrine is a composed PROP `[bonchi-2016-lawvere-composed-props; lack-2004-composing-props]` |
| oriented graded poset / alifib o-g-complex `[hadzihasanovic-2024-book; hadzihasanovic-alifib]` | topologically-sound diagram rewriting | we adopt its shape + soundness and add the enriched union-find as the *equality* authority |
| egg / egglog `[zhang-2023-egglog]` | relational e-matching, Datalog-with-equality | we reuse the relational matcher, but over 2-D `src`/`tgt` tables with the convex reading |

**The meta-spider.** The unifying object is this: *a wire is always a spider, on the enriched
union-find.* A bare wire is a degree-2 special-commutative-Frobenius node; a phaseless `(1,1)` spider
*is* a wire (a single UF edge); a spider of any `(n,m)` is one enriched node whose ordered ports carry
colour on `σ` and phase on `v`; and **fusion is `union` of nodes** (a shared leg merges two nodes).
Because a special commutative Frobenius algebra *is* a hypergraph vertex (Bonchi's *Frobenius =
hypergraph* `[bonchi-2022-string-diagrams-i]`), this is not an encoding but an identity. It gives an
**inductive, e-graph-like equality on top of multiple output wires**: the union-find that in egg
identifies single-output e-classes here identifies `(n,m)` spiders, and congruence closure lifts to the
coarity>1 setting because a spider's interchangeable output legs are quotiented as a multiset (the
`G_wire = Sₙ` leg-symmetry, §4.3).

There is a *sound* form of this and an *unsound* one, worth stating precisely because the unsound one is
tempting. **Do not union a spider's `n+m` legs (as wires) into one class**: that erases the phase (every
total wrongly proves equal) and the wire multiplicity (bialgebra and Hopf collapse `2 wires ≡ 1`, and
cross-colour spiders wrongly fuse). The sound node is the **incidence** — the ordered `σ`-legs plus the
`v`-value — and fusion is *node-merge*, keeping multiplicity. Equivalently (and cross-checked) one may
keep darts + explicit `α`-pairing edges; the `(1,1)` phaseless spider is a wire in both. The invariant
is: **keep the incidence; do not union legs-as-wires.**

This is also the point of departure from Ghica–Tiurin. In the e-hypergraph, `+` is a *functorial box* — a
first-class hyperedge that carries the join. Here the join is *engine-level*: it is a union edge with a
`(σ,v)` label; for nondeterministic alternatives the design reserves a `⊥`-row, which is **not shipped**.
**Meta-spider fusion replaces the `+` box** — two equivalent diagrams meet not by drawing a box around them
but by their output wires becoming one enriched class. The `+` box would survive only as the rare
*nondeterministic* `⊥`-row.

**Enrichment of the union-find: the doctrine matrix.** The doctrine is not a name the loop branches on;
it is a point in `(G, Q, G_wire, W)`, and the **tier** (the complexity/topology class) is the *join* of
every contributor's own tier. `G` is the sign group on the pointer (colour, orientation, crossing
parity); `Q` is the value group (phase, cost, rank); `G_wire` is the per-operator leg-symmetry; `W` is
the supply (which structural generators exist, and genuine operator data — which ops fuse, the comonoid
kind, the colour↔σ map) `[fong-spivak]`. The Delpeuch–Vicary results `[delpeuch-2022-braided-word-problem;
delpeuch-2022-normalization-planar]` fix where planar/symmetric/braided land; Bonchi I–II fix the
monogamy axis.

| doctrine | `G` (sign) | `Q` (value) | `G_wire` (legs) | wire is a spider? | tier | decided by |
| --- | --- | --- | --- | --- | --- | --- |
| Cartesian / coarity-1 | trivial | trivial | `Sₙ` | no (tree) | **SAFE**, ~P | congruence closure (hash-cons) |
| planar monoidal | trivial | trivial | `1` (ordered) | no | **SAFE**, P | exchange normalization `[delpeuch-2022-normalization-planar]` |
| symmetric monoidal | trivial | trivial | `Sₙ` | no | **AMBER**, P (left-connected) | convex CQ match mod `σ²=1` |
| Markov / affine | trivial | trivial | `Sₙ` | comonoid only | **AMBER**, P | copy/discard naturality |
| compact closed / rigid | trivial | trivial | `Sₙ` / `Zₙ` | cups+caps | **AMBER**, P | convex match + snake (yanking) |
| pivotal | trivial | trivial | `Zₙ` (cyclic) | duals | **AMBER**, P | planar cyclic legs |
| **Frobenius** | trivial | phase `Q` | `Sₙ` | **yes** | **RED**, NP-hard | sub-hypergraph iso (drop monogamy) `[bonchi-2022-string-diagrams-i]` |
| **ZX** | `ℤ/2` (colour) | `ℚ/2ℤ` (phase) | `Sₙ` | **yes** | **RED**, NP-hard | Frobenius + colour + Hadamard `[vandewetering-2020-zx-calculus]` |
| **braided** | `Bₙ` | `ℤ` (writhe) | `Bₙ` | — | **OUT**, unknot-hard | 3-D isotopy; saturation may diverge `[delpeuch-2022-braided-word-problem]` |
| ribbon / balanced | `Bₙ` | `ℤ` (framing) | `Bₙ` | — | **OUT** | framed isotopy |

Two orthogonal hardness axes generate the ladder: **crossing-involutivity** (`σ²=1` ⇒ tractable
symmetric; drop it ⇒ braided/3-D/unknot) and **monogamy** (present ⇒ monogamous-acyclic cospans; drop it
⇒ Frobenius/hypergraph-iso). SAFE/AMBER = meta-saturation is intended to terminate and be complete
(unproved once guards and canonizers are on, known issue 5); RED = NP-hard match,
budget-capped; OUT = diverges (the Reidemeister-II loop `σ;σ⁻¹ ⤳ id` is the archetypal special-edge
cycle). Both axes are topological `[delpeuch-2022-braided-word-problem; hadzihasanovic-2024-book]`.

### 4.3 The leg-symmetry group `G_wire` and Delpeuch's planar constraint

A generator's legs carry a positional **rank** (the row's `src`/`tgt` index), and the doctrine's
**wire-symmetry group** acts on that rank, quotiented at match/canon time to the doctrine's subgroup:

- `Sₙ` **symmetric** ⇒ forget the rank (a multiset — spiders are already sorted);
- `1` **free / non-symmetric** ⇒ exact order (the row *is* the rank);
- `Zₙ` **planar / pivotal** ⇒ up to cyclic rotation (cyclic-min) — the Delpeuch planar constraint that
  legs may rotate but not cross `[delpeuch-2022-normalization-planar]`;
- `Bₙ` **braided** ⇒ crossing on `σ` + `ℤ` writhe on `v` (braid normal form).

This is Zucker's *slotted* per-class symmetry `[steuwer-2025-slotted-egraphs]` living *beside* the
group-labelled pointer, not merged with it: `σ` on the pointer is an *offset* (two colours on one wire
must never be identified; the label guards and the label-aware `equiv` keep them apart), whereas leg-order is a *symmetry* (a quotient). There is a
second, orthogonal absorbed axis — operator **multiplicity**: `A` ⇒ sequence, `AC` ⇒ multiset (the `Sₙ`
quotient), `ACI` (idempotent) ⇒ set (duplicate legs collapse) `[delmas-2026-semi-persistent-egraph]`. Confluence of the
explicit-firing mode is governed by critical-pair analysis for string diagrams `[matsui-2025-critical-pair-enum]`.

### 4.4 Homoiconicity: the store is program, datum, and proof at once

The carrier is **homoiconic in the strong sense**: the *same* columnar store, the *same* kind of cells,
is read as a **program** (a theory of rules), a **datum** (a diagram to rewrite), and a **proof** (the
recorded trace) — distinguished only by *which grade the matcher treats as target vs as rule*, a
predicate on `grade`, **not a type**. There is no separate AST for rules and no separate proof-forest
object: a rule is a higher cell, and a proof is `level=proof` cells of the same store
`[hadzihasanovic-alifib; tiurin-2024-e-hypergraphs]`.

| reading of `G` | which cells | role of the Hom-arrow | classical analogue | produced / consumed |
| --- | --- | --- | --- | --- |
| **PROGRAM** (theory `T`) | grade `ℓ+1` rules, packaged as a grade-`(ℓ+2)` presentation | the Hom-arrow **is the rule** `L ⤳ R` | source code / a Datalog program / an axiom set | the *rules* argument of READ; meta-saturable as data |
| **DATUM** (diagram `d`) | grade-`ℓ` cells | the Hom-arrow is a **step acting on** `d` | the input value / a database | the *target* argument of READ; rewritten by WRITE |
| **PROOF** (the trace) | grade `ℓ+1` cells recorded by WRITE | the Hom-arrow is the **recorded witness** `σ·L ⤳ σ·R` | a derivation / an execution log | emitted by WRITE (sign on); read by `extract` |

The computation step is one binary, homoiconic operation:

```
apply :  (PROGRAM / rule)   ×   (DATUM)   ⟶   (DATUM′)   ×   (PROOF)
         a Hom-cell at ℓ+1       cells at ℓ      cells at ℓ      a Hom-cell at ℓ+1
```

It takes two homoiconic arguments and returns two homoiconic results, all cells of the *same* store. And
this is where the flags do their work: **the same `apply`, under different enrichment `E`, is a different
engine.** With `h = −1` it is e-graph merging (forget the proof output); with `h ≥ 0` it keeps the proof;
with the sign `G` on, the proof is oriented; with a tropical `Q`, the result carries a cost; with a
`[0,1]` `Q` on the *rule*, the step is *scheduled*. *Composition of arguments + choice of enrichment =
the engine's behaviour* — one operation, parameterised, not a zoo of modes. Extraction over *data* cells
yields the optimal program; the *same* extraction over *proof* cells yields the optimal proof.

### 4.5 Proof explanation, meta-saturation, and Enrichment Descent

**Proof explanation.** A proof is extracted from the `level=proof` cells: a spanning walk from `a` to `b`
whose edges are the recorded steps, each carrying its rule, direction, and `(σ,v)` `[flatt-2022-small-proofs-congruence]`.
The *proof primitives* are the rule-firings and the congruence/leg-permutation steps; a leg
canonicalisation under `G_wire` is itself a rewrite, and for topological soundness the permutation it
uses must be a *legal move of the doctrine* (free swaps for `Sₙ`; recorded rotations for `Zₙ`; a braid
word for `Bₙ`) `[zakhour-2026-proof-primitives]`.

**Meta-saturation on axioms.** Because a theory is *data* (a grade-`(ℓ+2)` object), saturating a theory
by its *own* rules is a well-defined operation — it computes the doctrine's coherent (Tietze/Squier)
normal form `[guiraud-2023-polygraphs-book; fscd-2025-coherent-tietze-polygraphs-hott]`. It is
also a *pruning* of the working rule set: **given an enrichment, if a rule's LHS and RHS both reduce to
the same canonical form, the rule need not fire in that enrichment.** A structural axiom that has been
*absorbed* (spider cocommutativity, once `G_wire = Sₙ` sorts legs) becomes *trivial* — the two sides are
already equal by construction, so meta-saturation deletes it from the fire-list. Changing the enrichment
therefore changes *which rules are non-trivial*: the more structure you absorb, the fewer rules fire.

**Enrichment Descent (the recursive proof strategy).** This yields a recursive account of proof. A step
justified "modulo enrichment `Gₖ`" — an absorbed structural step — can be *elaborated* into a sub-proof
over the theory restricted to the coarser enrichment `G_{k−1}`, recursively, down a well-founded ladder
whose base rung has no absorbed steps. Operationally, the absorbed **meta-spider** is *de-absorbed* into
explicit generator rows that fire as ordinary rules, and the sub-goal is re-proved at the finer
granularity. So one *proves first with absorption* (structural axioms silent, a short proof), then, to
zoom into an intermediate step, *changes to a more restrictive enrichment* and expands that one step into
explicit firings — a divide-and-conquer that terminates because the ladder is finite and each rung's
canonizer is convergent. This is the categorical face of Nelson–Oppen / Shostak theory-lemma expansion
and of egg's congruence recursion, generalised from "expand a congruence edge" to "expand an absorbed
canonizer edge into a lower-enrichment sub-saturation" (§7).

```python {.marimo}
# Fig 6. The homoiconic step apply(rule, datum) → (datum', proof). Here the ZX
# bialgebra rule's LHS: a Z-spider over an X-spider, the classic (2,2) interaction.
_bialg_lhs = zx.Z(1, 2, 0.0) @ zx.Z(1, 2, 0.0) >> (zx.Id(W) @ zx.Swap(W, W) @ zx.Id(W)) >> (zx.X(2, 1, 0.0) @ zx.X(2, 1, 0.0))
show(_bialg_lhs, 4.2, 3.0)
```

---

## 5. Applications

One line each; each is a doctrine (a point in `(G,Q,G_wire,W)`) plus a rule set, run through the *same*
loop.

- **Boolean & arithmetic circuits.** The classic egg/egglog target — optimise circuits under algebraic
  laws (De Morgan, absorption, constant folding) `[willsey-2021-egg; nandi-2021-rewrite-rules]`; here the
  laws are absorbed enrichments, so AC no longer blows up the graph.
- **Quantum circuits & ZX-calculus.** `G = ℤ/2` (colour), `Q = ℚ/2ℤ` (phase); spider fusion, colour
  change, Hadamard involution, bialgebra, Hopf — the full completeness rule set `[vandewetering-2020-zx-calculus; pyzx]`,
  with circuit-optimisation and equality-checking as saturation + extraction; the ZH/GAG ideal-theoretic
view `[gao-2026-graphical-algebraic-geometry]` is a further oracle.
- **Tensor networks.** Contraction and factorisation as spider fusion/unfusion; the TASO/TENSAT
  graph-substitution corpus `[yang-2021-tensat]` gives thousands of verified `lhs ≅ rhs`.
- **Proofs in logic & diagrammatic first-order logic.** The `CBΣ`/first-order-logic string calculus
  `[bonchi-2024-diagrammatic-fol]`; entailment is directed `≲`, so this needs one-way proof search,
  which the engine does not yet realise (known issue 2).
- **Proofs *of* diagrams (interactive-prover augmentation).** Replay and search the worked-proof corpora
  of chyp `[chyp]` and the ZX literature; export certificates to Lean/mathlib `[mathlib4; rossel-2026-pen-paper-eqsat-lean]`.
- **Linear logic & λ-calculus.** String diagrams for the λ-calculus `[ghica-2023-string-diagrams-lambda-calculi]`
  and linear-lambda-as-trivalent-maps `[zeilberger-2015-linear-lambda-trivalent-maps]`; binders ride the
  `parent` (scope) column and α-equivalence rides the `G = Sym` slotted coordinate `[tiurin-2025-e-graphs-bindings]`;
  the binder theory is second-order algebraic `[fiore-mahmoud-2010-second-order-algebraic-theories]`, and the
  directed-`Hom` reading is directed type theory `[chu-north-2026-twisted-type-theory; neumann-2025-judgmental-dtt]`.
- **Chemistry graphs.** Reaction networks as monoidal diagrams; disconnection rules for retrosynthesis,
  where a molecule's ICER normal form is a saturation target `[bonchi-2022-string-diagrams-ii]`.
- **CCG / categorical NLP.** discopy's original domain `[defelice-2020-discopy]`: augment
  distributional-compositional pipelines with theory-driven rewriting and normalisation.
- **Compiler & program optimisation.** The MLIR eqsat dialect `[merckx-2025-eqsat-mlir-dialect]` and
  Herbie-style numerical rewriting `[panchekha-2015-herbie]` — non-destructive rewriting with a cost model,
  now with categorical structure and checkable proofs.

---

## 6. Practical examples

Each example is a `prove(lhs, rhs)` query: build both diagrams in discopy, saturate under the doctrine's
axioms, and check the two sit in one e-class. The figures are the actual diagrams; the prose says *which
enrichment coordinate does the work* — the recurring point that a structural law is an enrichment, not a
firing.

### 6.1 Spider fusion (Frobenius / ZX) — the value coordinate `v`

`Z(2,1) ; Z(1,2) ⤳ Z(2,2)`, with phases adding: `0.25 + 0.5 = 0.75`. The two connected same-colour
spiders **fuse to one node** carrying the external legs; the phase is the accumulated value `v`. Fusing to
a *wrong* phase (`0.99`) must **fail** — the value coordinate is checked, not ignored.

```python {.marimo}
_fuse_lhs = zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5)   # ⤳ zx.Z(2, 2, 0.75)
show(_fuse_lhs, 3.0, 2.2)
```

### 6.2 Colour distinctness (ZX) — the sign coordinate `σ`

`Z(2,1) ; X(1,2)` must **not** fuse to `Z(2,2)`: green and red spiders are different colours. Colour is
the sign `σ ∈ ℤ/2` on the connecting wire. Spider fusion only merges σ-compatible neighbours of the same
op, the matcher's label guard rejects a cross-colour redex, and `equiv` compares labels as well as roots,
so the two stay distinct. (`assert_eq` itself does not detect a conflicting label on an already-merged pair.)

```python {.marimo}
_zx_lhs = zx.Z(2, 1, 0.0) >> zx.X(1, 2, 0.0)      # ⤳̸ zx.Z(2, 2, 0.0) : colours don't fuse
show(_zx_lhs, 3.0, 2.2)
```

### 6.3 Hadamard is self-inverse (ZX) — the sign fold `ℤ/2`

`H ; H ⤳ id`, but `H ≠ id` and `H;H;H ⤳ H`. The Hadamard is a signed union-find edge (sign `1`); two
`H`s XOR to sign `0` = identity, three XOR to sign `1` = one `H`. The sign-aware `eq` keeps `H ≠ id`
distinct. This is the von-Neumann one-sign-bit-per-edge observation made literal.

```python {.marimo}
_hh = zx.H >> zx.H                                 # ⤳ zx.Id(zx.PRO(1))
show(_hh, 2.2, 2.2)
```

### 6.4 The Frobenius law — cocommutative output legs (`G_wire = Sₙ`)

`(δ ⊗ id);(id ⊗ μ) = (id ⊗ δ);(μ ⊗ id)`: both sides fuse to the single `S(2,2)` spider, and the two
webs match because the spider's **output legs are interchangeable** — the `Sₙ` leg-symmetry compares them
as a multiset, no firing.

```python {.marimo}
_m, _d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
_frob_lhs = (_d @ fr.Id(X)) >> (fr.Id(X) @ _m)     # = (fr.Id(X) @ _d) >> (_m @ fr.Id(X))
show(_frob_lhs, 3.4, 2.4)
```

### 6.5 Special law / snake — absorbed identity removal

`δ ; μ = id_X`: comultiply then multiply fuses to a single `S(1,1)`, and the phaseless `(1,1)` spider *is*
a wire (an absorbed identity-removal), so it collapses to `id`. The compact-closed yanking `(ε ⊗ id);(id ⊗ η) = id`
is the same phenomenon one grade of connectivity up.

```python {.marimo}
_special = fr.Spider(1, 2, X) >> fr.Spider(2, 1, X)   # ⤳ fr.Id(X)
show(_special, 2.6, 2.4)
```

### 6.6 Bialgebra & Hopf — where saturation earns its keep

The bialgebra law relates a comultiply-then-multiply to a `2×2` grid of the dual operation; the antipode
law defines the Hopf antipode. These are the rules under which `2 wires ≢ 1` must be preserved (monogamy
dropped ⇒ the RED tier), and they are the reason additive, non-destructive saturation matters: no single
rewrite orientation reaches the normal form, but the saturated e-graph contains it and extraction reads it
out `[bonchi-2022-string-diagrams-i]`.

```python {.marimo}
_bialg_rhs = zx.X(2, 1, 0.0) >> zx.Z(1, 2, 0.0)    # one side of the bialgebra law
show(_bialg_rhs, 2.8, 2.4)
```

---

## 7. Future work, open questions, and what to prove

**Completing the enrichment lattice.** The leg-symmetry `G_wire` is built for `Sₙ` (symmetric) and `1`
(free); `Zₙ` (planar/pivotal, cyclic-min) and `Bₙ` (braided, braid normal form) complete it and make
planar and braided *first-class* rather than approximated — the `Bₙ` case needs the **category-valued**
union-find (`inverse` optional), since a braid is non-abelian `[delpeuch-2022-braided-word-problem]`.

**The two soundness axes, made independent.** Diagram rewriting needs a **convex / path-induced
filter** — contract the matched set and test acyclicity, `O(V+E)` `[hadzihasanovic-2024-book]` — at
object level as well as for *meta-saturation* (rewriting rules-on-rules, `dim 3`). This is a
*connectivity* condition, orthogonal to the *label* condition (the `σ` colour guard); a sound engine
maintains both. The filter ships (`core/_convex.py`) behind a conservative per-rule gate;
characterising exactly which rules and tiers can skip it is the main open soundness task.

**Enrichment Descent, formalised.** §4.5 sketched the recursive expansion of an absorbed step into a
finer sub-proof. What to prove: it is *terminating* (well-founded on the enrichment ladder) and
*endpoint-preserving* (each rung's canonizer is explain-complete / convergent), with a *trusted-leaf*
fallback for non-convergent rungs. This is the categorical Nelson–Oppen/Shostak lemma expansion, and it
is the mechanism by which "prove first with absorption, then zoom in by restricting the enrichment"
becomes an algorithm rather than a slogan.

**Proof export and primitives.** Thread the real `(σ,v)` onto proof edges (every shipped recording site
currently stores the identity label `(0,0)`, so the label fold is vacuous), record leg-permutations as first-class proof steps, and export the resulting
certificate to Lean/mathlib `[rossel-2026-pen-paper-eqsat-lean; zakhour-2026-proof-primitives; mathlib4]`.
The MST-for-shortest-proof selection of `[flatt-2022-small-proofs-congruence]` becomes available once
edges carry the `(σ,v)` weight.

**Scheduling and learning.** Frame rule scheduling as a `[0,1]` quantale mask on rules (reweight, don't
recompile) and connect it to differentiable extraction `[cai-smoothe-asplos-2025]` and parallel matching
`[vandercruysse-2026-parallel-customizable-eqsat]`; a learned scheduler over the enrichment mask is open.

**Simplifications to seek.** The supply `W`'s connectivity booleans (`symmetric`, `braided`, `duals`)
should *derive* from the per-operator groups `(G, Q, G_wire)`, leaving only genuine operator data (which
ops fuse, the comonoid kind, the colour↔σ map) irreducible — collapsing the last flags into algebra. And
the conjecture that every named engine (egg, egglog, alifib, a proof-producing rewriter) is a *single
point* in `E = (G, h, Q, add, W)`, with the loop never branching on anything but `E`, is the organising
claim the whole design is a bet on `[suciu-2025-semantic-foundations-eqsat; zucker-2025-omelets-onions]`.

**Theorems to establish.** (i) *Truncation:* idempotent `+` = `(−1)`-truncation of the Hom = eqsat;
untruncated = proof-producing `[fscd-2025-coherent-tietze-polygraphs-hott]`. (ii) *Symmetries for proving:* which symmetries a theorem prover should build in is itself a design question
`[olejniczak-2026-rewriting-categories]`, and e-graph *intersection* has known limitations
`[flatt-2022-egraph-intersection]`. *Faithfulness = tier:*
dimension-wise acyclicity ⟺ the columnar reading is faithful ⟺ SAFE/AMBER ⟺ matching is polynomial. (iii)
*Meta-saturation = doctrine identity = canonizer construction*, one computation, whose termination is the
tier. (iv) *Adequacy:* the enriched loop's fixpoint is the free enriched model, extending
`[suciu-2025-semantic-foundations-eqsat]` to the `(σ,v)`-labelled setting.

---

## References

Citations use the keys of the project bibliography, `references/references.bib` (regenerated by
`scripts/gen_bib.py`). Papers cited along the way — the soundness chain
`[hadzihasanovic-2024-book; hadzihasanovic-alifib]`, the e-graph/DPO bridge
`[tiurin-2024-e-hypergraphs; biondo-2025-eggs-adhesive]`, the eqsat semantics
`[suciu-2025-semantic-foundations-eqsat; zucker-2025-omelets-onions]`, the doctrine zoo
`[selinger-2011-string-diagrams-survey; bonchi-2022-string-diagrams-i]`, and the proof/Lean line
`[flatt-2022-small-proofs-congruence; rossel-2026-pen-paper-eqsat-lean]` — all resolve there.

