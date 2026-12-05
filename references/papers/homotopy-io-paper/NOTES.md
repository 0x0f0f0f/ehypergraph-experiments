---
type: paper
key: corbyn-2024-homotopy-io
title: "homotopy.io: a proof assistant for finitely-presented globular n-categories"
authors: [Corbyn, Heidemann, Hu, Sarti, Tataru, Vicary]
year: 2024
venue: "FSCD 2024 / arXiv 2402.13179"
arxiv: "2402.13179"
url: "https://arxiv.org/abs/2402.13179"
slug: homotopy-io-paper
summary: >
  homotopy.io: web-based proof assistant for finitely-presented
  semistrict higher categories (associative n-categories). Point-and-
  click graphical interface. Describes: data-structure encoding,
  memoisation, layout, rendering, the collapse/contraction/expansion
  algorithms for homotopy construction, typechecking. Performance-
  critical engineering details in a resource-constrained (browser) setting.
consult_for: >
  The Diagram type as an alternative carrier — code-first comparator to the
  SoA store of `docs/SEMANTICS.md` §3; homoiconicity (one store that both runs
  and renders).
---

# homotopy.io: a proof assistant for finitely-presented globular n-categories

**arXiv:** 2402.13179 · **Authors:** Corbyn, Heidemann, Hu, Sarti, Tataru, Vicary · **Source:** see SOURCE.md

## TL;DR

**Code-first higher-cat proof assistant** in the browser. Uses
**associative n-categories** (ANC) for semistrict equality; data
structure is a **`Diagram` term** (recursive zigzag construction);
key operations: collapse, contraction, expansion, typecheck, layout.
Heavy memoisation to keep the browser performance budget.

## When to consult (carrier design, `docs/SEMANTICS.md` §3)

- **The Diagram type vs our SoA carrier.** This is the chief
  comparator. Diagram = nested zigzag (a recursive tree). Our SoA =
  flat sharded columns. Cite this for **the encoding question**.
- **Layout = render** (one store that both runs and renders).
  homotopy.io shows this is achievable; cites
  `[tataru-vicary-2024-string-diagram-layout]` for the layout LP.
- **Browser performance.** All hot paths are vectorisable / cacheable
  / memoised — same constraint as our numba-only `core/`.

## Key contributions

1. **Diagram type encoding** — a finitely-presented semistrict
   $n$-cat as a tree of zigzags; well-formedness inductive.
2. **Collapse / contraction / expansion** — local homotopy moves.
3. **Typechecking** — verifies a composite makes sense.
4. **Memoisation** — every subterm hashed; sharing critical.
5. **Layout** — the LP-based renderer of
   `[tataru-vicary-2024-string-diagram-layout]`.

## Connection to the e-hyp engine carrier

| homotopy.io           | our carrier                                              |
| --------------------- | -------------------------------------------------------- |
| Diagram (recursive)   | cell row (flat) + grade tower                            |
| collapse              | REBUILD (idempotent quotient)                            |
| contraction/expansion | $(\text{step})$ rule application                         |
| Term hash             | hashcons on $(op, \mathrm{canon}(src))$                  |
| Memo table            | $\mathrm{matcher\_cache}[\mathrm{theory\_id}]$           |
| LP layout             | (no renderer — `tataru-vicary-2024-string-diagram-layout`) |

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
