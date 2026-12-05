---
type: paper
key: vandewetering-2020-zx-calculus
title: "ZX-calculus for the working quantum computer scientist"
authors: [van de Wetering]
year: 2020
venue: "arXiv preprint"
arxiv: "2012.13966"
url: "https://arxiv.org/abs/2012.13966"
slug: zx-calculus
summary: >
  A self-contained tutorial and literature review of the ZX-calculus, a graphical
  language for quantum computation: quantum circuits and states are ZX-diagrams
  (Z/X spiders + Hadamard boxes) rewritten by a small set of graphical rules
  (spider fusion, copy, bialgebra, Hopf). ZX-diagrams are universal for qubit
  linear maps and several rule sets are complete for Clifford+T and beyond.
consult_for: >
  Choosing the equational rewrite rules (spider fusion, bialgebra, Hopf) for the
  quantum/ZX theory in the e-hyp engine (`ehyp/theories/zx.py`, partial) and as
  background for quantum diagram rewriting tests in the Bonchi Frobenius /
  interacting-Hopf-algebra tradition.
---
# ZX-calculus for the working quantum computer scientist

**Cite as:** van de Wetering (2020), *ZX-calculus for the working quantum computer scientist* · **arXiv:** [2012.13966](https://arxiv.org/abs/2012.13966) · **Source:** see `SOURCE.md`

## TL;DR

Self-contained **tutorial + literature review** for the **ZX-calculus**: quantum circuits and states as **ZX-diagrams** (Z-spiders / X-spiders + Hadamard boxes) with a small set of **graphical rewrite rules** (spider fusion, copy, bialgebra, Hopf, …). ZX-diagrams are **universal** for qubit linear maps; several rule sets are **complete** for Clifford+T and beyond. Essential background for **quantum diagram rewriting** in the Bonchi Frobenius / interacting-Hopf-algebra tradition.

## When to consult this paper

- Extending the **ZX theory** in the e-hyp engine (`ehyp/theories/zx.py`, partial: scalar-free, Euler decomposition of H and the general π-copy rule not yet stated; multi-Frobenius rules per `bonchi-string-diagrams-i/`)
- Choosing **rewrite rules** for spider fusion, bialgebra, Hopf — the standard equational core used across the ZX literature
- Explaining **why only connectivity matters** (deform diagrams freely) vs tree-based term e-graphs
- Circuit optimisation, Clifford simplification, T-gate / phase-gadget reasoning — reference proofs in §5–§6
- **Not** for relational e-matching implementation details (`relational-e-matching/`) — use this for **what rules** to saturate, not **how to match**

## Key contributions

- Gentle **§2–§5** introduction: circuits → ZX, spiders, composition, rewrite rules with motivation
- **Review §6–§10:** Clifford / graph states, MBQC, ZH-calculus, Toffoli, completeness landscape (Oxford vs Nancy)
- **Categorical §7:** ZX from **compact closed** + **interacting Hopf algebras** (Bonchi–Sobociński–Zanasi)
- **Appendix cheatsheets** — generator matrices, basic + derived rules (use PDF / zxcalculus.com)
- Bibliography pointer: https://zxcalculus.com/publications.html

## Method

### ZX-diagrams as tensor networks + rewrite rules

**Generators:**

- **Z-spider** (white dot), phase α:

```
... α ...  := |0…0⟩⟨0…0| + e^{iα} |1…1⟩⟨1…1|
```

- **X-spider** (grey dot) — same in |+⟩, |−⟩ basis (Eq. 22)
- **Hadamard** (square box): conjugates Z ↔ X
- **Wire** = identity; **empty diagram** = scalar
- **Cup/cap**, **swap** — symmetry and self-duality (§3.3)

**Composition:** horizontal = matrix multiply; vertical = tensor (Kronecker) product.

**Convention:** white = Z, grey = X (not green/red — accessibility); global phases / non-zero scalars often ignored.

### Core rewrite rules (§4, Figure 1)

| Rule | Meaning | Eq. ref (paper.txt) |
|------|---------|---------------------|
| **Spider fusion** (f) | Same-colour spiders merge; phases add mod 2π | (47) |
| **Identity removal** (i) | Phaseless 2-wire spider = wire | (51) |
| **π-copy** (c) | X through Z-spider copies to outputs | (53) |
| **State copy** | |0⟩, |1⟩, |+⟩, |−⟩ through spiders | (56) area |
| **Hadamard** (h) | H² = id; colour change through dots | (14)–(18) |
| **Bialgebra** (b) | COPY/XOR interaction | (66) |
| **Hopf** | Parallel Z–X wires → scalar | (72) area |

**Spider fusion (structure):**

```
... α ... β ...  =  ... α+β ...
     (same colour, connected)
```

**Bialgebra intuition:** phaseless Z-spider = COPY (coalgebra); phaseless X-spider = XOR (algebra); commutation of COPY and XOR is bialgebra law (65) → diagram (66).

**Hopf rule:** essential to cancel **parallel wires between opposite-colour spiders** — without it, proofs like "two CNOTs cancel" stall after fusion (§4.5, Eqs 67–70).

### Only connectivity matters (§3.3)

ZX-diagrams can be treated as **undirected multigraphs** with vertex labels (type Z/X, phase, incident wires). Deform in the plane without changing semantics — same design principle as Frobenius string diagrams in `bonchi-string-diagrams-i/`.

### Clifford and graph-like diagrams (§6)

- **Graph states** ↔ ZX with Z-spiders on edges
- **Local complementation / pivoting** — rewrite rules for graph-like ZX
- **Gottesman–Knill** — diagrammatic proof sketch
- Simplification pipeline: fuse → remove identities → Hopf parallel wires → extract circuit

### Categorical origins (§7)

- ZX in **dagger compact closed** categories
- Z- and X-spiders form **interacting Hopf algebras** / **Hopf-Frobenius** structure (Bonchi, Sobociński, Zanasi — cited as [17])
- **!-boxes** for parametric / infinite diagrams
- Completeness = every equality of linear maps provable from rules (fragment-dependent)

### Extensions (§8–§10)

- **ZH-calculus** — H-boxes for Toffoli / phase gadgets; Fourier transform diagrammatically
- **Discard**, classical control, mixed states
- **Qudits** — higher-dimensional spiders

## Results

- **Universality:** any qubit linear map represented by some ZX-diagram (§3.7)
- **Completeness (survey):** Clifford+T and full quantum fragments — multiple competing complete rule sets (Oxford, Nancy, Euler decomposition routes, §9)
- **Applications cited:** circuit optimisation, MBQC, surface codes, lattice surgery, error correction, SAT/#SAT, NLP-on-QC

## Assumptions & limitations

- **Review paper** — not one canonical complete calculus; rule sets differ by fragment
- **Scalar policy:** global phases often dropped — watch when translating to exact unitary equivalence
- **PDF text lossy** — phases `π`, matrices, and Figure 1 rule sheet need `paper.pdf` or zxcalculus.com cheatsheets
- **e-hyp engine:** `theories/zx.py` is a partial ZX presentation (rules hold up to non-zero scalars; Euler decomposition and general π-copy missing); whether spider fusion, H²=id and colour change are absorbed or fire as rules depends on the enrichment preset (`ZX`, `ZX_EXPLICIT`, `ZX_ABSORBED`). Bonchi's **multi-Frobenius** extension (Part I §5) is the rewrite-theory bridge, not this review's egg-style saturation
- Conventions vary across literature (time direction, Z/X colours) — check per paper

## Open questions / things to verify

- Which **complete rule set** to port next for e-hyp engine tests (Clifford-only vs full)?
- Phases in `theories/zx.py`: interned analysis values on the cell (`val`) today — how should Euler decomposition and general π-copy be stated?
- **Hopf + bialgebra** as rewrite rules in equality saturation — congruence closure cost on spider-rich e-graphs
- Integration with the **DisCoPy** quantum module (`discopy.quantum.zx` is what `theories/zx.py` targets)

## References to follow up

- **Original ZX** — Coecke & Duncan 2008
- **Interacting Hopf algebras** — Bonchi, Sobociński, Zanasi 2014/2015 (`bonchi-string-diagrams-i/` cites IB)
- **Completeness** — Backens, de Beaudrap, Jeandel, Perdrix, Vilmart (survey §9)
- **PyZX** — practical tool (mentioned §1.2)
- **Frobenius rewrite theory** — `bonchi-string-diagrams-i/` (DPO on hypergraphs)

## File map

- `paper.pdf` — full review, Figures 1–6, Appendices A–B cheatsheets
- `paper.txt` — readable prose (lossy math)
- `SOURCE.md`, `arxiv-id.txt`

## Predecessor-prototype alignment cheat sheet

Mapping notes written against the predecessor prototype; names below are historical.

```
ZX concept              ehyp / Bonchi
────────────────────────────────────────────
Z/X spider              App(op, args) + phase const
Spider fusion           rewrite rule in Theory
Hopf / bialgebra        Frobenius + IB equations (Part I)
Only connectivity       hypergraph isomorphism (Frobenius)
Hadamard                extra generator (not in SCFA alone)
Saturation              theory.saturate() + match.py
Proof certificate       verify_proof() on rule apps
Phase mod 2π            custom normalisation / extraction cost
```

**Priority for quantum work:** phase-aware spiders + fusion/copy/bialgebra/Hopf rules (partially in `theories/zx.py`); use `bonchi-string-diagrams-i/` for hypergraph/DPO semantics beyond tree e-graphs.
