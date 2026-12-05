---
type: web
key: nlab-grothendieck-fibration
title: "Grothendieck fibration"
authors: [nLab authors]
year: 2025
venue: "nLab (wiki page; revision fetched 2026-06-05)"
url: "https://ncatlab.org/nlab/show/Grothendieck+fibration"
slug: nlab-grothendieck-fibration
summary: >
  The nLab definition of a Grothendieck (cartesian) fibration: a functor
  p : E -> B such that every base morphism f₀ : x₀ -> p(y) has a *cartesian* lift.
  Covers cartesian morphisms (the universal-factorisation property), cleavage /
  cloven vs *split* fibrations, *fibres* E_b = p^{-1}(b), *reindexing* / base-change
  functors f^* : E_b -> E_a, and the Grothendieck construction giving the
  2-equivalence Fib(B) ≃ [B^op, Cat] (fibrations over B ⇄ B-indexed categories =
  contravariant pseudofunctors into Cat). A fibration is a "nonalgebraic"
  presentation of an indexed category: reindexing is determined only up to iso.
consult_for: >
  The precise definition behind the fibration reading of doctrines that was
  considered during the design (`docs/SEMANTICS.md` §4 does not adopt it: a doctrine
  there is a coherent normal form, not a fibration): cartesian morphism,
  cleavage/split, fibre, reindexing = base change = substitution, and the
  Grothendieck-construction equivalence fibrations ⇄ indexed categories. Pair with
  `[nlab-categorical-semantics-dtt]` (the DTT reading) and
  `[streicher-fibered-categories-benabou]` (the worked lecture-note proofs of these
  same definitions).
---

# Grothendieck fibration (nLab)

**Cite as:** nLab, *Grothendieck fibration*,
https://ncatlab.org/nlab/show/Grothendieck+fibration (rev. fetched 2026-06-05)
`[nlab-grothendieck-fibration]`.

> **Source caveat:** wiki page, captured as a paraphrase digest (see `SOURCE.md`).
> Formal statements below are reconstructed; verify against the live page and
> `[streicher-fibered-categories-benabou]` (which proves the same defs verbatim).

## Definition (fibration)

A **Grothendieck fibration** is a functor `p : E → B` such that for every object
`y ∈ E` and every morphism `f₀ : x₀ → p(y)` in `B`, there exists a **cartesian
morphism** `f : x → y` in `E` with `p(f) = f₀` — a **cartesian lift** of `f₀`
to `y`. (Such fibrations are also called *cartesian fibrations* / *fibred
categories* / "categories fibered over `B`".)

## Cartesian morphism

A morphism `f : x → y` in `E` is **cartesian** iff for every `g : z → y` in `E`
and every `w : p(z) → p(x)` in `B` with `p(f) ∘ w = p(g)`, there is a **unique**
`ŵ : z → x` in `E` with `g = f ∘ ŵ` and `p(ŵ) = w`. (Universal factorisation:
maps into `y` whose base factors through `p(f)` lift uniquely through `f`.)

```
   z
   │ \
 ŵ │   \ g
   ↓     ↘
   x ──f──→ y          downstairs:   p(z) ──w──→ p(x) ──p(f)──→ p(y)
                                       \________ p(g) ________↗
```

Equivalently (the "weak/liberal" variant, see Streicher Def 2.1 remark): `f` is
cartesian iff every `ψ : z → y` with `p(ψ) = p(f)` factors uniquely through `f`
by a **vertical** arrow; with cartesian arrows then required closed under
composition. Both definitions yield the same notion of fibration.

## Fibres and vertical morphisms

The **fibre** over `b ∈ B` is `E_b = p^{-1}(b)`: objects of `E` mapping to `b`,
morphisms mapping to `id_b` (the **vertical** morphisms). The fibres depend
**(contravariantly) pseudofunctorially** on `b`.

## Cleavage, cloven, split

- **Cleavage:** a choice, for every `y ∈ E` and `f₀ : a → p(y)`, of a cartesian
  lift. By the axiom of choice a functor is a fibration **iff** it admits some
  cleavage. A fibration with a chosen cleavage is **cloven**.
- **Split fibration:** a cleavage closed under composition and identities, i.e.
  the chosen lifts satisfy `Cart(id) = id` and `Cart(g∘f) = Cart(f) ∘ Cart(g, …)`
  on the nose. A split fibration has **strictly functorial** reindexing
  `(g f)^* = f^* g^*` (not merely up to iso). (See
  `[streicher-fibered-categories-benabou]` Def 3.1; not every fibration is
  splittable.)
- **Weakly cartesian** morphism: satisfies the cartesian property only when the
  base factor `w` is an identity; composites of weakly-cartesian need not be
  weakly-cartesian (the gap that splitness controls).

## Reindexing / base change

Given a cleavage, each `f : a → b` in `B` induces a **reindexing** (base-change /
substitution) functor `f^* : E_b → E_a`, sending `e` to the source `f^*(e)` of
the chosen cartesian lift of `f` to `e`. `f^*` is determined by a universal
property, hence **unique up to isomorphism** — which is exactly why a fibration
is a "**nonalgebraic**" structure (it does not pin down the functors on the
nose, unlike a pseudofunctor which specifies them). In the DTT reading
(`[nlab-categorical-semantics-dtt]`) **reindexing = substitution**.

## Grothendieck construction: fibrations ⇄ indexed categories

There is an **equivalence of 2-categories**

```
   Fib(B)  ≃  [B^op, Cat]
```

between `Fib(B)` (fibrations over `B`, cartesian functors, vertical natural
transformations) and `[B^op, Cat]` (contravariant **pseudofunctors** `B^op → Cat`
= **B-indexed categories**). The right-to-left functor is the **Grothendieck
construction** `∫ : [B^op, Cat] → Fib(B)`, `F ↦ ∫F`:

- objects of `∫F` are pairs `(I, X)` with `I ∈ B`, `X ∈ F(I)`;
- morphisms `(J,Y) → (I,X)` are pairs `(u : J→I, α : Y → F(u)(X))`;
- `p = ∫F` projects to the `B`-component.

Left-to-right takes a fibration to its pseudofunctor of fibres `b ↦ E_b` (via a
cleavage). So a fibration is just an indexed category "with the canonical-iso
bureaucracy hidden" — this is the cleaner home for the contexts→types
assignment, exactly the trade highlighted by Streicher and used by the DTT
semantics.

## Relation to the doctrine layer

A design option considered was to read the doctrine layer as a fibration: the base
indexes "doctrine contexts", fibres are the diagrams/types over a context,
cartesian lifts give the canonical reindexing (substitution) of a diagram along a
context map, and the indexed-category view (Grothendieck construction) is the
"doctrine = a pseudofunctor of fibres" reading. `docs/SEMANTICS.md` §4 does not
adopt it (a doctrine is the coherent normal form of a presentation). This page
supplies the exact definitions (cartesian, cleavage, split, fibre, reindexing) and
the fibration ⇄ indexed-category equivalence, should that reading be revisited.

## References to follow up

- Alexander Grothendieck (the originating construction).
- `[streicher-fibered-categories-benabou]` — worked lecture-note treatment with
  proofs (Def 2.1/2.2 cartesian & fibration; §3 split fibrations + Fibered Yoneda;
  §13–14 change of base).
- `[jacobs-1999-categorical-logic-type-theory]` — fibrations for logic/type theory.
- `[nlab-categorical-semantics-dtt]` — the DTT reading (reindexing = substitution).

## File map

- `page.md` — fetched page content (paraphrased capture; see SOURCE.md)
- `SOURCE.md` — provenance + fidelity caveats
- `NOTES.md` — this file
