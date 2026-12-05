---
type: paper
key: zucker-2026-lifting-egraphs
title: "Lifting E-Graphs: A Function Isn't a Constant"
authors: [Zucker]
year: 2026
venue: "EGRAPHS 2026"
arxiv: "2606.22734"
url: "https://arxiv.org/abs/2606.22734"
slug: lifting-egraphs
summary: >
  Represents rigid, α-canonical variables in an e-graph by fattening integer e-ids
  with thinning bitvectors (a "lifting" = which context slots a subterm actually
  depends on), lift-pulling smart constructors, and a thinning-aware union-find whose
  parent edges carry a thinning (a category element, not a group element). A variable's
  context is treated as part of *what* a term is, not *where* it is — so a function of
  one variable is genuinely not the same object as the same function embedded in a
  larger context.
consult_for: >
  Why binder/variable handling in e-graphs is unsound if a group action (renaming/
  thinning) is not lifted *contravariantly* through binders — and why e-hyp engine's
  point-free carrier (no λ, no named variables) is structurally insulated. Also: a
  union-find with category-valued (non-group) edge annotations, close kin to the
  enriched-UF σ/v pointer annotation.
---

# Lifting E-Graphs: A Function Isn't a Constant

**Cite as:** Zucker (2026), *Lifting E-Graphs: A Function Isn't a Constant* · **arXiv:** [2606.22734](https://arxiv.org/abs/2606.22734) · **Source:** see `SOURCE.md`

## TL;DR

Named variables in e-graphs cause bloat (gensym), scope-hygiene bugs (`x*0=0` leaks a
free `x` under a binder), and both missed sharing and over-sharing. Zucker replaces
names with **thinnings**: a subterm's e-id is fattened to a `FatId = (thinning, int)`,
where the thinning bitvector records *which* of the ambient context's variables the
subterm actually depends on. A `lift_t` combinator adds redundant (dropped) arguments;
smart constructors pull `lift` as high as possible (co-de-Bruijn normal form), yielding
an α-aware hash cons. A **thinning-aware union-find** then unions lifted e-ids by peeling
off common liftings — and its edge annotations are drawn from a *category*
(thinnings), not a group, refuting the folklore that group axioms are required for
union-find edge annotations.

## When to consult this paper

This paper explains **why a point-free carrier dodges an entire class of binder
unsoundness.**
Re-read it when:

- You are tempted to add named variables, λ, or any binder to `syntax`/`core`. The paper's
  slogan "**a function isn't a constant**" / "**the context `x,y ↦ _` is not where a term is,
  it is part of what a term is**" is the exact reason: a group action (renaming/thinning) must
  be lifted *contravariantly* through a binder — `lam` does *not* commute with liftings (it
  has a *different* lift-pulling / transfer rule than pointwise combinators, §7). Get that
  wrong and you assert `R² = R¹` and unsoundness ensues. Our coarity-1-fragment / point-free
  diagrams have **no binder and no named variable**, so this failure mode cannot arise — that
  is the point-free escape hatch to cite.
- Designing or justifying the **enriched union-find** (`ehyp/core/_uf.py`, σ∈G on the pointer,
  `docs/SEMANTICS.md` §3). This paper is a concrete cousin: annotations live on UF **parent edges**
  and are composed during `find`; but the annotations are **thinnings (a category), not a
  group** — union must control edge direction and sometimes mint a fresh id (make-set parent).
  Directly relevant to the claim that our pointer enrichment need not be a group.
- Reasoning about **α-canonical / rigid variables** and dimension-indexing: `var_{di}` =
  the i-th variable in a size-d context, semantically a projection `R^d → R`; a pointwise
  op like `sin_d : (R^d→R)→(R^d→R)` is the partial application `sin ∘ _`. This is the
  functional-lifting-combinator view that our enriched-directed-equality-saturation story
  should stay compatible with.
- Thinking about e-matching that must **compose thinnings while descending argument edges**
  (§5) — relevant if the matcher ever grows context-awareness.

## Key contributions

- **Thinnings as first-class lift data.** A thinning `t` is a bitvector (1=keep, 0=drop),
  i.e. a strictly monotonic map between finite ordered sets; `lift_t : (R^{popcnt t} → R) →
  (R^{len t} → R)`. Thinnings have identity + composition → a category (relative of the
  simplex category), *not* a group.
- **Fat e-ids + lift-pulling smart constructors** = α-aware hash cons even without a
  union-find. Pull `lift` up through every function symbol (co-de-Bruijn normal form,
  McBride 2018); leftover minimal thinnings reconcile argument contexts. Dimension doubles
  as a **nameless free-variable analysis** ("known constant in dropped directions").
- **Thinning union-find**: unions lifted e-ids `lift_i(a)=lift_i(b)` by peeling common
  liftings to learn `a=b` (liftings are injective, like `cons`). Handles redundancy
  (`x*0=0`), forced orientation, and irreconcilable liftings via a fresh make-set parent.
- **Refutes "group axioms are necessary for UF edge annotations"** — a category suffices
  given control of union direction + fresh-id generation.
- Positions binders (§7) as higher-order projection functions `(R^n→T)→(R^{n-1}→S)` —
  variables are the essential subtlety; binding is "inessential" and follows the same
  machinery with a different transfer rule.

## Method

**Pointwise compositional semantics** (`src/lifting.tex`):

```
⟦42_d⟧        = v_0,…,v_{d-1} ↦ 42
⟦var_{di}⟧    = v_0,…,v_{d-1} ↦ v_i
⟦sin_d(t)⟧    = v_0,…,v_{d-1} ↦ sin(⟦t⟧(v_0,…,v_{d-1}))
⟦t +_d s⟧     = v_0,…,v_{d-1} ↦ ⟦t⟧(v_0,…,v_{d-1}) + ⟦s⟧(v_0,…,v_{d-1})
```

`var_{di}` is a projection `R^d → R`; `sin_d ∼ sin ∘ _`.

**The two structural lift rules** (the whole algebra):

```
1. ∀X.    lift_i(lift_j(X)) = lift_{i·j}(X)        (lift compaction / composition)
2. ∀X,Y.  f(lift_i(X), lift_i(Y)) = lift_i(f(X,Y)) (lift pulling / homomorphism)
```

Rule 2 oriented right-to-left `f(lift_i(X),lift_i(Y)) → lift_i(f(X,Y))` is what the smart
constructor performs: examine the common lifting of args, peel it off, intern the e-node,
put the common lifting back before returning the `FatId`. Example normalization:
`sin_2(var_{20}) := lift_{10}(sin(var))`.

**Thinning category.** The paper gives short Python listings (`src/lifting.tex`): a
thinning is a `list[bool]` with `dom` = length and `cod` = popcount; composition walks the
outer thinning and pulls entries from the inner one at each kept position.

**Thinning union-find.** A fat id is `(thinning, int)`; each parent edge carries a
thinning that `find` composes on the way to the root. `union` finds both roots; if the ids or
thinnings differ it takes the weakest common thinning (`wct`, bitwise AND), mints a fresh class
`z` at that intersection context, and points both old roots at `z` via their residual thinnings
(`div`). This make-set-parent generalization handles even irreconcilable liftings (e.g.
`x,y ↦ x*0 = 0*y`). Simpler asymmetric annotated UFs (offset/group, monus, factor/LCM) are shown
first as a ladder; the thinning UF is the category-valued endpoint.

**E-matching** (§5) descends argument edges **composing thinnings** as it goes, justified
by the lift-pushing rule `lift_t(f(e1,e2)) → f(lift_t(e1),lift_t(e2))`:

```
lift_i(e1)              =? f(?a,?b)              goal
lift_i(f(e2,e3))        =? f(?a,?b)              e-class expand e1 → f(e2,e3)
f(lift_i(e2),lift_i(e3))=? f(?a,?b)              lift-pushing
⇒ ?a = lift_i(e2) ∧ ?b = lift_i(e3)             decompose f
```

Redundancy edges `e_child → lift_k(e_parent)` are simplest handled by **failing the match**
(matching there just rewrites redundant-variable expressions); optionally solvable by
factoring `lift_i(e_parent) = lift_{?j}(lift_k(e_parent))` which can have multiple solutions.

## Assumptions & limitations

- **No binders yet.** Bindings are explicitly *further work* (§7); the paper only does the
  variable/context layer. The binder lift-pulling rule differs from the pointwise one and is
  unimplemented.
- **E-matching through redundancy is deliberately punted** (recommend match-fail); full
  factoring is combinatorial (multiple thinning solutions).
- Unioning objects of **different context sizes does not type-check** and is treated as user
  error — soundness relies on that discipline.
- Prototype-level Python listings, no benchmarks; a design/position paper (EGRAPHS 2026
  workshop), not an evaluated system.
- Figures (e-graph pictures) are external images, not reproducible from source (see SOURCE.md).

## Open questions / things to verify

- Whether the thinning-UF make-set-parent generalization is confluent / terminating under
  saturation, and how much redundant-class growth it induces in practice.
- The precise contravariant transfer rule for binders — the paper asserts "not that
  different" but does not give it. If e-hyp engine ever models a binder-like construct via a
  functor, this is the rule to get right.
- How the category-valued (non-group) UF annotation maps onto e-hyp engine's enriched-UF
  pointer (σ∈G, v∈Q): our enrichment is currently group-flavored; this paper is evidence the
  algebra could be weakened to a category with the right union-direction control.

## References to follow up

- **[McBride 2018]** *Everybody's Got to Be Somewhere*, EPTCS 275:53–69 — co-de-Bruijn
  syntax; direct inspiration for pulling lifts up.
- **[Schneider et al. 2025]** *Slotted E-Graphs: First-class support for (bound) variables
  in e-graphs*, PACMPL 9(PLDI) — the α-equivalence e-graph this work relativizes (drops
  permutative renaming, keeps redundancy).
- **[Maziarz et al. 2021]** *Hashing Modulo Alpha-Equivalence*, PLDI 2021 — related α-hashing.
- **[Willsey et al. 2021]** *egg: Fast and Extensible Equality Saturation*, PACMPL 5(POPL)
  — base e-graph.
- **[Zucker 2025]** *Omelets Need Onions: E-graphs Modulo Theories via Bottom-Up E-matching*
  — the EMT framing fat-ids slot into.
- **[Nieuwenhuis & Oliveras 2003]** *Congruence Closure with Integer Offsets* — offset UF,
  ancestor of the annotated-UF ladder.
- **[Gonçalves & Kokke 2025]** *Thinning Thinnings: Safe and efficient binders*, TYPES 2025
  — compact bitvector thinnings.

## File map

- `alphaxiv.md` — readable full text (NOTES base)
- `src/lifting.tex` — LaTeX source, exact math + Python listings (root, only `.tex`)
- `SOURCE.md` — provenance (figures are images, no TikZ)
- `arxiv-id.txt` — for re-fetching
