---
type: paper
key: bonchi-2022-string-diagrams-i
title: "String Diagram Rewrite Theory I: Rewriting with Frobenius Structure"
authors: [Bonchi, Gadducci, Kissinger, Sobocinski, Zanasi]
year: 2022
venue: "MSCS 2022"
arxiv: "2012.01847"
url: "https://arxiv.org/abs/2012.01847"
slug: bonchi-string-diagrams-i
summary: >
  Part I of the Bonchi et al. trilogy gives a sound and complete correspondence
  between rewriting string diagrams modulo special commutative Frobenius algebra
  (SCFA) structure and double-pushout rewriting with interfaces (DPOI) on
  Sigma-labelled hypergraphs, where syntactic SMC+Frobenius equations collapse to
  hypergraph isomorphism (free theory iso to a PROP of discrete-interface cospans).
consult_for: >
  Implementing string-diagram rewriting via hypergraphs (Frobenius wire
  structure, DPO matchers) and understanding why full DPOI is sound for Frobenius
  theories but not bare SMC (the motivation for Part II's convex restriction).
---

# String Diagram Rewrite Theory I: Rewriting with Frobenius Structure

**Cite as:** Bonchi et al. (2022), *String Diagram Rewrite Theory I* · **arXiv:** [2012.01847](https://arxiv.org/abs/2012.01847) · **Source:** see `SOURCE.md`

## TL;DR

Part I of the Bonchi et al. rewrite-theory trilogy gives a **sound and complete** correspondence between (1) rewriting string diagrams modulo **special commutative Frobenius algebra (SCFA)** structure and (2) **double-pushout rewriting with interfaces (DPOI)** on Σ-labelled hypergraphs. Frobenius generators (merge/split/copy/discard wires) make “only connectivity matters”: syntactic SMC+Frobenius equations collapse to hypergraph isomorphism. The free theory `S_Σ + Frob` is isomorphic to a PROP of discrete-interface cospans `Csp_D(Hyp_Σ)`. This is the foundation for **convex** DPO on plain SMC (Part II).

## When to consult this paper

- Implementing **string-diagram rewriting via hypergraphs** rather than term rewriting modulo axioms in Python.
- Adding **Frobenius wire structure** (branching/merging wires, cups/caps) to theories (`theories/frobenius.py`, `theories/zx.py`) — e.g. quantum circuits, signal-flow graphs, IB/ZX-like systems.
- Understanding why **full DPOI** is sound for Frobenius theories but **not** for bare SMC (motivation for Part II’s convex restriction).
- Designing **DPO-based matchers** (cf. `references/repos/chyp.md`) or future **e-hypergraph** matching in the e-hyp engine.
- Proving **termination** of Frobenius-rich theories (Interacting Bialgebras case study; normal-form strategy via hypergraph invariants).
- Explaining the gap between **term-tree** saturation and true diagram rewriting on graphs.

## Key contributions

- Formal **SMT / PROP / FROP** syntax for string diagrams with Frobenius structure.
- Combinatorial model: **Σ-hypergraphs with interfaces** as cospans in `Csp_D(Hyp_Σ)`.
- **Isomorphism of PROPs:** `⟦·⟧ : S_Σ + Frob → Csp_D(Hyp_Σ)` (characterisation theorem).
- **Sound & complete rewriting:** syntactic `⇒` on `S_Σ + Frob` ↔ DPOI steps on interpreted hypergraphs.
- Extension to **multiple Frobenius algebras per sort** (ZX, Interacting Bialgebras).
- **Termination strategy** for Interacting Bialgebras via hypergraph reduction orderings.
- Confluence connection: DPOI admits **Knuth–Bendix-style** critical-pair analysis (developed in Part III).

## Method

### Symmetric monoidal theories (SMT) and PROPs

An **SMT** is `(Σ, E)` where Σ is a monoidal signature (operations `o : n → m`) and E equations between Σ-terms built with:

- sequential composition `;`
- parallel (tensor) `⊕`
- identities `id_n` and symmetries `σ_{m,n}`

A **PROP** is a symmetric strict monoidal category with objects ℕ and `⊕` = addition on objects. The SMT presents a PROP `S_{Σ,E}` by quotienting terms modulo SMC laws (Figure 1 in paper) and E.

**Syntactic rewriting in a PROP:** rule `⟨l, r⟩ : i → j` applies when

```
m ──a──► n  =  m ──c₁──► i ──l──► j ──c₂──► n
m ──b──► n  =  m ──c₁──► i ──r──► j ──c₂──► n
```

(decompositions are equalities **modulo SMC axioms**).

### Special commutative Frobenius algebra (SCFA)

Extra generators per object (drawn as wire merge/split/copy/delete):

```
Σ_Frob = { μ : 2→1,  η : 0→1,  δ : 1→2,  ε : 1→0 }
```

Equations: commutative monoid laws for `(μ, η)`, cocommutative comonoid laws for `(δ, ε)`, plus **Frobenius** and **special** laws (eq. `frob-laws`, `special-law` in LaTeX).

A category where **every object** carries a chosen SCFA is a **hypergraph category** (also called **Frobenius category** in related work). Intuition: wires may branch and merge; only **connectivity** of the underlying graph matters for the Frobenius fragment.

### FROPs (Frobenius PROPs)

A **Frobenius theory** is `(Σ, E)` over signature `Σ' = Σ + Σ_Frob`. A **FROP** is a PROP with a fixed SCFA on object `1` (extended to all objects by tensor power). The free FROP `freehyp_{Σ,E}` is written `⟦Σ, E⟧` in the paper — morphisms are Σ'-terms modulo SMC + Frobenius + E.

### Hypergraphs and interfaces

**Hypergraph** `G`: nodes `G_*`, and for each `(k,l) ∈ ℕ²` hyperedges `G_{k,l}` with ordered source/target maps into nodes. Category `Hyp` is adhesive (presheaf topos).

**Σ-hypergraph:** labelled copy of signature hypergraph `G_Σ` (one node, hyperedges = operations).

**Cospan with interfaces:** `m → G ← n` in `Hyp_Σ`; composition via pushout on carriers. **Discrete-interface cospans** `Csp_D(Hyp_Σ)` form a PROP (objects = natural numbers).

**Interpretation maps:**

- `⟦·⟧ : S_Σ → Csp_D(Hyp_Σ)` — generator `o : n→m` → cospan with one hyperedge `o` between discrete boundaries.
- `⟦·⟧_Frob : Frob → Csp_D(Hyp_Σ)` — Frobenius generators → small wiring diagrams (spiders).
- Copairing `⟦·⟧ : S_Σ + Frob → Csp_D(Hyp_Σ)` is a **PROP isomorphism** (Thm. characterisation / 3.9).

### Rewiring

For syntactic term / diagram `d : m → n`, **rewiring** `⌜d⌝ : 0 → m+n` bends all inputs to outputs (uses compact structure from cups). Rewriting `d ⇒_{⟨l,r⟩} e` iff `⌜d⌝ ⇒_{⟨⌜l⌝,⌜r⌝} ⌜e⌝`. Rewired rules have interface `i+j` on a single boundary — ready for hypergraph interpretation.

### DPOI (double-pushout rewriting with interfaces)

Given `G ← J` and rule span `L ← K → R`, a **DPOI step** `(G ← J) ⇝ (H ← J)` exists when:

```
        L ◄── K ──► R
        │         │
        ▼         ▼
        G ◄── C ──► H
            ▲
            J
```

marked squares are pushouts; interface `J` preserved.

Compared to plain DPO:

- Interfaces model diagram boundaries (inputs + outputs as coproduct).
- Match condition is **stronger**: pushout complement must respect the interface factorisation.
- Enables **decidable local confluence** via critical pairs (unlike ground DPO).

**Main rewriting theorem (Thm. `thm:frobeniusrewriting`):**

```
d ⇒_{⟨l,r⟩} e   iff   ⟦⌜d⌝⟧  DPOI_{⟦⌜l⌝,⌜r⌝}  ⟦⌜e⌝⟧
```

for rules on `S_Σ + Frob`.

### Multi-Frobenius extension

When several incompatible Frobenius structures coexist (e.g. two spider colours in ZX, or IB’s two algebras), the paper extends the isomorphism and DPOI correspondence using **coloured PROPs**, **chrome** annotations, and rigid DPO on tagged hypergraphs. Adequacy theorem: normal-form + rigid DPO simulates multi-Frobenius rewriting.

### Interacting Bialgebras (proof of concept)

Theory IB combines two Frobenius-like structures; termination shown via hypergraph **reduction ordering** (branching depth, right-depth on hyperedges) — much simpler on graphs than syntactic SMC modulo.

## Results

- **Correctness:** PROP isomorphism + rewriting adequacy (soundness ⟹ and completeness ⟸).
- **Multi-Frob:** extended adequacy for disjoint unions of Frobenius systems.
- **IB termination:** reduction strategy terminates (confluence deferred to Part III).
- **Complexity remark (Part II, Remark 36):** with Frobenius, pushout complements may be non-unique for non-left-linear rules — intentional, matches wire-merging freedom.

## Assumptions & limitations

- Works in **strict** SMC / PROP setting (symmetries as permutations, not braiding).
- Frobenius case assumes **special commutative** Frobenius on each object (SCFA), not general Frobenius or bialgebras alone.
- **Faithful** embedding `S_Σ ↪ Csp_D(Hyp_Σ)` requires **no** Frobenius quotient — image is **monogamous acyclic** cospans (Part II, Thm. 25).
- ar5iv HTML loses some diagram detail; use LaTeX for exact proof dependencies.
- Does **not** cover plain SMC rewriting — that is Part II (**convex DPOI**).
- The e-hyp engine does not implement hypergraph DPO; this paper explains the target semantics.

## Terminology note: “convex” vs “convex bicategories”

These Bonchi papers do **not** use **convex bicategories** (that notion appears in other diagrammatic-logic work, e.g. cartesian/linear bicategories). Part II introduces **convex sub-hypergraphs** and **convex matches** — a graph-theoretic condition ensuring a match region is a `;`-/`⊕`-factor of the whole diagram. See Part II `NOTES.md`.

## Open questions / things to verify

- Should Frobenius theories be saturated modulo SCFA (as the `FROBENIUS` enrichment does for `theories/frobenius.py`) or via convex matching only?
- Can relational e-matching be extended to **hyperedge patterns** on monogamous acyclic graphs?
- Compare with **Quantomatic** / **DisCoPy rewriting** — this paper subsumes Frobenius in DPOI vs trace-based open graphs.

## References to follow up

| Paper | arXiv | Relevance |
|-------|-------|-----------|
| String Diagram Rewrite Theory II (SMC / convex DPO) | 2104.14686 | Next step without Frobenius |
| String Diagram Rewrite Theory III (confluence) | 2109.06049 | Critical pairs for convex DPOI |
| Bonchi et al. ESOP 2017 / related conference precursors | — | Original DPOI ↔ Frobenius fragments |
| Dixon & Kissinger open graphs | — | Prior graph rewriting (no Frobenius mod) |
| Ehrig et al. borrowed contexts | — | Related interface rewriting |
| Flatt et al. small proofs | — | Different line (e-graph proof production) |

## File map

- `paper.html` — ar5iv HTML (primary)
- `metadata.atom` — bibliographic metadata
- `arxiv-id.txt` — `2012.01847`
- `SOURCE.md` — provenance and re-fetch instructions
- `NOTES.md` — this file

## Connection to the e-hyp engine

| Paper concept | e-hyp engine |
|---------------|-------------------|
| SMC equations (assoc, interchange, sym) | `theories/monoidal.py`, `theories/symmetric.py` |
| DisCoPy diagrams → carrier | `functors/diagram_carrier.py` (lower), `functors/carrier_diagram.py` (extract) |
| Equality saturation | interpreted e-matcher (`functors/carrier_matcher/_ematch.py`), not DPO |
| Proof certificates | `core/proof.py` — e-graph explanation forest, not hypergraph rewrite traces |
| Future e-hypergraphs | Not implemented; tutorial notes arXiv:2504.14340 |

**Practical takeaway:** Term-tree saturation is adequate for the SMC interchange law. For rewriting that **slides boxes past loops** or merges wires, you need either (a) Frobenius + full DPOI (this paper) or (b) SMC + **convex DPOI** (Part II).
