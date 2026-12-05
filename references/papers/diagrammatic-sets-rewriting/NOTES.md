---
type: paper
key: hadzihasanovic-2020-diagrammatic-sets-rewriting
title: "Diagrammatic sets and rewriting in weak higher categories"
authors: [Hadzihasanovic]
year: 2020
arxiv: "2007.14505"
url: "https://arxiv.org/abs/2007.14505"
slug: diagrammatic-sets-rewriting
summary: >
  The foundational paper: diagrammatic sets are presheaves on a category of atoms (regular molecule shapes
  with a greatest element) — combinatorial directed cell complexes that are both higher-dimensional rewrite
  systems and topologically sound models of weak omega-categories, built on Steiner's directed complexes.
  Proves a homotopy hypothesis for the infinity-groupoids in the model.
consult_for: >
  The theoretical foundation behind the rewalt data-structures paper: diagrammatic sets as a presheaf topos
  (presheaves on the atom category), regular directed complexes / molecules, internal equivalences, the weak
  omega-category model, and why this presheaf topos is dual to a C-set/ACSet-style carrier.
---

# Diagrammatic sets and rewriting in weak higher categories

**Cite as:** Hadzihasanovic (2020), *Diagrammatic sets and rewriting in weak higher categories* · **arXiv:**
[2007.14505](https://arxiv.org/abs/2007.14505) · **Source:** see `SOURCE.md` (LaTeX e-print — exact math +
TikZ; 94 pp.).

## TL;DR
Revisits Kapranov–Voevodsky's idea of *spaces modelled on combinatorial pasting diagrams*, recast as a
framework for **higher-dimensional rewriting** and the basis of a **model of weak ω-categories**. Builds on
Steiner's **directed complexes**: individuates convenient classes (**regular directed complexes / molecules**),
develops **diagrammatic sets** as presheaves on a category of atoms, studies an **internal notion of
equivalence**, and singles out as weak ω-categories those diagrammatic sets where every composable diagram is
equivalent to a single cell. Defines a **semistrict** model with algebraic composites, embeds strict
ω-categories into it, and proves a **homotopy hypothesis** for the ∞-groupoids (also pinpointing a specific
mistake in the Kapranov–Voevodsky proof).

## When to consult this (in this project)
- The **foundations** behind `papers/data-structures-diagram-rewriting/` (`rewalt`): the abstract structure
  the data structures implement. Read for the categorical content the ACT-paper compresses.
- The **topos angle**: a diagrammatic set is a **presheaf on the atom category** `⊙` ⇒ they form a presheaf
  topos `Set^{⊙^op}` — the *neighbour-side* topos to a C-set/ACSet-style carrier topos. The two are
  Poincaré-dual encodings of the same higher-categorical content.
- For **topological soundness**: this paper is where soundness + homotopy hypothesis are established, a
  property the e-hyp engine carrier does not have in general (see `docs/SEMANTICS.md` §9 for the
  oriented-thin case).

## Contents / structure (the paper's own outline)
1. **Regular directed complexes** — the Steiner-style combinatorial foundation (oriented graded posets,
   molecules, atoms, roundness/spherical boundary).
2. **Operations on molecules** — pasting `#_k`, boundaries `∂α`, the rewrite `U ⇒ V`.
3. **Classes of molecules** — the well-behaved inductive subclasses (regular molecules / atoms).
4. **Diagrammatic sets** — presheaves on the atom category; diagrams = maps `U → X`; cells (atom shapes);
   diagrammatic complexes as generated-by-cells presheaves (the colimit presentation).
5. **Equivalences** — an *internal* notion of equivalence between cells/diagrams.
6. **Diagrammatic ω-categories** — the weak ω-category model: those `X` in which every composable diagram is
   linked by an equivalence to a single cell; a **semistrict** model giving algebraic composites.
7. **Nerves of strict ω-categories** — the embedding of strict ω-categories into the model.
8. **Homotopy hypothesis** — for the ∞-groupoids of the weak model.

## Key ideas (prose; exact statements in `src/`)
- **Why not polygraphs / strict higher categories.** Strict higher categories stayed popular in
  higher-dimensional rewriting (Burroni/Guiraud–Malbos polygraphs) and ACT (string diagrams rely on
  low-dimensional coherence), but Simpson refuted the strict homotopy hypothesis (strict 3-categories miss
  some 3-types). Diagrammatic sets give a *weak* model that is *topologically sound* and recovers the homotopy
  hypothesis — the motivation later cashed out computationally in the `rewalt` paper.
- **Pasting diagrams as data.** A diagram's *shape* is a regular directed complex (oriented graded poset);
  a diagrammatic set assigns actual labels/cells to shapes via presheaf structure; rewriting is *pasting along
  subdiagrams* / filling with higher cells.
- **Directedness = orientation.** Each cell's boundary splits into input/output halves (the `{+,-}` Hasse
  edge-labelling), which is exactly what makes a directed cell complex a *rewrite system* (LHS = input
  boundary, RHS = output boundary) and not merely a space.

## Relevance to e-hyp engine (summary)
This is the source establishing that the oriented-graded-poset world is (i) a **presheaf topos** and (ii)
**topologically sound** — two properties present on the neighbour side and not established for the e-hyp
engine carrier. It also fixes the vocabulary (regular directed complex, atom, molecule, roundness, internal
equivalence) the two newer papers use. Heavy on diagrams — for any figure an argument depends on, read the
TikZ in `src/` (e.g. `complexes.tex`, `braiding*.tex`) rather than the extracted text.

## References to follow up
- Steiner (1993), *The algebra of directed complexes* — the directed-complex foundation.
- Kapranov & Voevodsky (1991), *∞-groupoids and homotopy types* (the refuted claim) ; Simpson (1998).
- Hadzihasanovic & Kessler (2023), *Data Structures…* arXiv:2209.09509 — the implementation;
  *Higher-Dimensional Subdiagram Matching* arXiv:2304.09216 — matching.

## File map
- `alphaxiv.md` — readable full text (NOTES base)
- `src/complexes.tex` — regular directed complexes / oriented graded posets (exact)
- `src/operations.tex`, `src/classes.tex` — pasting, boundaries, molecule classes (exact)
- `src/diagrammatic.tex`, `src/equivalences.tex`, `src/omegacats.tex`, `src/nerves.tex`, `src/homotopy.tex`
  — diagrammatic sets, internal equivalence, weak ω-cat model, nerves, homotopy hypothesis (exact)
- `paper.pdf` — original PDF · `SOURCE.md` — provenance · `arxiv-id.txt` — for re-fetching
