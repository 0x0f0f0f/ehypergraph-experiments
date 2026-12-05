---
type: paper
key: selinger-2011-string-diagrams-survey
title: "A survey of graphical languages for monoidal categories"
authors: [Selinger]
year: 2011
venue: "New Structures for Physics, Springer LNP 813, 2011"
arxiv: "0908.3347"
url: "https://arxiv.org/abs/0908.3347"
slug: selinger-string-diagrams-survey
summary: >
  The canonical reference for the hierarchy of monoidal-category doctrines and
  their string-diagram graphical languages, covering every rung from plain
  monoidal through braided, symmetric, autonomous, pivotal, traced, compact
  closed, to dagger and bicategory variants, with coherence theorems and a summary
  lattice (Table 10).
consult_for: >
  Adding a new doctrine rung to the doctrine lattice or checking the coherence
  status of a doctrine — the authoritative codebook for the doctrine zoo and its
  nomenclature.
---
# A survey of graphical languages for monoidal categories

**Cite as:** Selinger (2011), *A survey of graphical languages for monoidal categories* · **arXiv:** [0908.3347](https://arxiv.org/abs/0908.3347) · **Source:** see `SOURCE.md`

## TL;DR

The canonical reference for the hierarchy of monoidal category doctrines and their string-diagram graphical languages. Covers every rung from plain monoidal through braided, symmetric, autonomous, pivotal, traced, compact closed, to dagger and bicategory variants, with coherence theorems and the summary lattice (Table 10). This is the codebook for the doctrine ladder (`docs/SEMANTICS.md` §4; presentations in `ehyp/theories/`).

## When to consult this paper

- **Adding a new doctrine rung**: Selinger gives the precise axioms, graphical language, and coherence status for every candidate.
- **Checking coherence theorem status** for a doctrine (proven / conjectured / folklore): Table 10 is the authoritative summary, including the `d`/`i` ambient-dimension classification and the `c` coherence certificate.
- **Nomenclature disambiguation**: "rigid" = "autonomous", "sovereign" = "pivotal", "ribbon" = "tortile", "compact closed" = symmetric autonomous (Selinger §4.8) — look here first before using any of these names.
- **Writing the doctrine-lattice diagram**: the arrows of Selinger's Table 10 are forgetful functors, i.e. the doctrine inclusions.
- **Choosing absorption flags** for an enrichment (`Supply` in `ehyp/core/enrichment.py`): Selinger's graphical equalities are the exact axioms an absorbed doctrine must satisfy.
- **Designing the graphical language** for any DisCoPy backend: Selinger specifies exactly which wire isotopies and box rotations are valid at each doctrine level.

## Key contributions

- Systematic survey of 20+ monoidal category variants; unified under one graphical-language framework.
- Coherence theorem for each variant (Table 10 p.~100): the graphical language is complete for equational reasoning *modulo the stated isotopy*.
- Explicit naming conventions and cross-references between competing terminologies in physics, CS, and pure mathematics.
- New notions introduced for completeness: *spacial* monoidal categories (§3.2), planar and braided *traced* categories (§5.1–§5.5).

## The doctrine hierarchy

Each rung in Selinger's survey, with the e-hyp engine presentation where one exists (most are partial; see each file's docstring):

| Selinger section | Doctrine | Graphical language | Coherence | `ehyp/theories/` |
|---|---|---|---|---|
| §2 | plain category | directed graph | trivial | — |
| §3.1 | (planar) monoidal | isotopy in the plane | Mac Lane ⟦lit⟧ | `monoidal.py` |
| §3.2 | spacial monoidal | + sliding past scalars | new in survey | — |
| §3.3 | braided monoidal | 2.5D (over/under crossings) | Joyal–Street ⟦lit⟧ | `braided.py` |
| §3.5 | **SMC** | isotopy = isomorphism | Joyal–Street ⟦lit⟧ | `symmetric.py` |
| §6.1 | **cartesian** | + diagonal/discard wires | Fox ⟦lit⟧ | `cartesian.py` |
| §4.1 | (planar) **autonomous** | + cup/cap, snake = id | conjectured | `rigid.py` |
| §4.2 | (planar) **pivotal** | + wire rotation 360° | conjectured | `pivotal.py` |
| §4.8 | **compact closed** | = symmetric autonomous | Kelly–Laplaza ⟦lit⟧ | `compact_closed.py` |
| §5.7 | **symmetric traced** | isotopy + feedback loop | Joyal–Street–Verity ⟦lit⟧ | `traced.py` (stub) |
| §7.1 | dagger monoidal | + dagger (conjugate wire) | Abramsky–Coecke | — |
| §7.3 | **dagger pivotal** | + dagger + pivotal | conjecture | — |
| §8 | bicategories | regions = 0-cells, nodes = 2-cells | Street ⟦lit⟧ | — |

**Note:** gs-monoidal, Markov/CD, hypergraph/Frobenius, and CBoR are not in Selinger's survey — they come from Corradini–Gadducci, Fritz, and Carboni–Walters respectively. Selinger covers the *non-cartesian-non-Frobenius* side of the doctrine lattice.

## Key axioms (for doctrine absorption)

### Symmetric monoidal (§3.5)

Swap `c_{A,B} : A⊗B → B⊗A` satisfies:
```
c_{B,A} ∘ c_{A,B} = id_{A⊗B}            (self-inverse)
c_{A⊗B,C} = (c_{A,C} ⊗ id_B) ∘ (id_A ⊗ c_{B,C})   (hexagon)
c_{A,I} = ρ_A ∘ λ_A^{-1}               (unit coherence)
```
Coherence: every well-formed equation follows from axioms iff it holds in the graphical language up to *isomorphism* of diagrams.

### Compact closed / symmetric autonomous (§4.8)

A right autonomous symmetric monoidal category: each `A` has a dual `A*` with
```
η_A : I → A* ⊗ A    (unit / cup)
ε_A : A ⊗ A* → I    (counit / cap)
(id_A ⊗ ε_A) ∘ (η_A ⊗ id_A) = id_A     (snake identity, right)
(ε_A ⊗ id_{A*}) ∘ (id_{A*} ⊗ η_A) = id_{A*}  (snake identity, left)
```
The twist `θ_A = id_A` (trivial, because symmetric). Graphical: bending wires freely; cups and caps satisfy the snake equations.

### Right traced (§5.1 — axioms in modern form)

`Tr^X_R : hom(A⊗X, B⊗X) → hom(A, B)` satisfying:
```
(a) Tightening (nat. in A,B):  Tr^X((g⊗id_X) ∘ f ∘ (h⊗id_X)) = g ∘ Tr^X(f) ∘ h
(b) Sliding (dinat. in X):     Tr^Y(f ∘ (id_A⊗g)) = Tr^X((id_B⊗g) ∘ f)
(c) Vanishing:                 Tr^I(f) = f  and  Tr^{X⊗Y}(f) = Tr^X(Tr^Y(f))
(d) Superposing:               Tr^X(g⊗f) = g ⊗ Tr^X(f)
```

### Symmetric traced (§5.7)

Symmetric monoidal + a single `Tr^X` (not left/right — the symmetry makes them equal). Coherence: Theorem 5.22 — well-formed equations follow from axioms iff they hold up to *isomorphism* of diagrams. The e-hyp engine's `theories/traced.py` is a stub for this doctrine: the trace axioms are not yet stated, and yanking/vanishing hold only through the `SYMMETRIC` enrichment's trace absorption.

## The summary chart (Table 10)

Columns: doctrine name, typical diagram, `d` (diagram dimension), `i` (ambient isotopy dimension), `c` (coherence status). Key rows:

- `(planar) monoidal`: d=2, i=2, c=Mac Lane
- `spacial monoidal`: d=2, i=2, c=new
- `symmetric monoidal`: d=2, i=∞ (= iso), c=Joyal–Street
- `compact closed`: d=2, i=3 (or ∞), c=Kelly–Laplaza
- `symmetric traced`: d=2, i=iso, c=Joyal–Street–Verity
- `dagger compact closed`: d=2, i=3f (framed), c=Abramsky–Coecke

Arrows in Table 10 = forgetful functors (the doctrine inclusions); each arrow can be reversed syntactically to give a doctrine embedding.

## Architecture for DisCoPy

The hierarchy Selinger codifies is exactly the inheritance hierarchy DisCoPy implements:
- `monoidal.Category` → `monoidal.Functor`
- `braided.Category` extends monoidal + symmetry data
- `symmetric.Category` adds `c_{A,B} = c_{B,A}^{-1}`
- `traced.Category` adds `Tr`
- `compact.Category` adds duals (cup/cap)
- `dagger.Category` adds the †

A doctrine-inference step would detect which rung applies and absorb the corresponding axioms. Selinger's coherence theorems are what would justify each absorption: absorbed axioms hold up to isotopy in the graphical language. In the e-hyp engine this is a design direction, not an established soundness result (soundness is established only for the cartesian, coarity-1 fragment with trivial enrichment).

## Assumptions & limitations

- Coverage is *symmetric*-monoidal biased; non-symmetric (planar) variants get less coherence proof detail.
- "Coherence" means complete equational theory — it does *not* mean decidability of diagram equality (that requires further work for non-standard isotopies).
- Survey is written for mathematicians; all graphical rules are in figures (not extractable from the HTML in text form). Read `paper.html` with a browser for the diagrams.
- Section 9 ("Beyond a single tensor product") discusses DAFOL precursors (two monoidal products) but briefly; see Bonchi–Di Giorgio–Haydon–Sobociński for the full treatment.

## Open questions / things to verify

- Does Selinger's spacial monoidal coherence (Theorem 3.4) hold under algebraic absorption? (Might be needed for doctrine rungs between planar and symmetric.)
- The dagger pivotal coherence is listed as "conjectured" in Table 10 — check before relying on it for an absorption flag.
- Remark 3.11 (multiple pivotal structures on same tortile cat) may matter if we detect pivotal structure from a presentation that has a non-canonical twist.

## References to follow up

- Joyal–Street, "The geometry of tensor calculus" (1991) — proof of symmetric monoidal coherence
- Joyal–Street–Verity, "Traced monoidal categories" (1996) — Theorem 5.22 proof
- Kelly–Laplaza, "Coherence for compact closed categories" (1980) — §4.8 source
- Abramsky–Coecke, "A categorical semantics of quantum protocols" (2004) — dagger compact closed
- Fong–Spivak, "Supplying Bells and Whistles" (arXiv 1908.02633) — the supply framework for doctrine detection

## File map

- `paper.html` — primary content (ar5iv HTML, 4.3 MB)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
