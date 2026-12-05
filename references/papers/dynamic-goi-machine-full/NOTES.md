# The Dynamic Geometry of Interaction Machine: A Token-Guided Graph Rewriter

**arXiv:** 1803.00427 · **Authors:** Muroya & Ghica (2019) · **Source:** see SOURCE.md

## TL;DR

Journal extension of the CSL 2017 DGoIM paper. Presents a single unified abstract machine — the Dynamic GoI Machine — that interleaves token-passing (GoI) with graph rewriting to implement three evaluation strategies: call-by-need, left-to-right call-by-value, and right-to-left call-by-value. Soundness and completeness proven via a "sub-machine semantics"; time cost classified as "efficient" in Accattoli's taxonomy.

## When to consult this paper

- When designing an abstract machine over a string-diagram or e-hypergraph substrate (DGoIM's graph is a MELL-derived string diagram)
- When reasoning about efficiency of evaluation strategies on rewrite-based machines
- When relating graph rewriting to token-passing (the two modes the DGoIM interleaves)
- When extending destructive hypergraph rewriting toward a cost-aware execution model

## Key contributions

- **DGoIM framework:** abstract machine combining token-passing with graph rewriting, parameterised by when to trigger rewrites ("passes-only" = call-by-name; "rewrites-first" = call-by-need/value)
- **Three evaluation strategies in one machine:** switched only by the graph-node type used for application (`@` for call-by-need, `→@` for LR-call-by-value, `←@` for RL-call-by-value)
- **Sub-machine semantics:** intermediate term calculus with explicit substitutions `[x ← u]` and enriched focus markers `LtM` serving as the correctness bridge
- **Efficiency result:** time cost is polynomial in β-step count — "efficient" in Accattoli's taxonomy

## Method

### Term syntax

The sub-machine calculus extends untyped λ-calculus with explicit substitutions and three application nodes:

```
t ::= x | λx.t | t @ t | t →@ t | t ←@ t | t[x ← t]
v ::= λx.t
```

`@` = call-by-need, `→@` = left-to-right CBV, `←@` = right-to-left CBV. A term using applications of a single strategy corresponds to one evaluation strategy.

### Sub-machine transitions

Focus marker `LtM` selects the active redex. Key rules (from Fig 1):

```
Lt @ uM      7→ε  LtM @ u                           (search left)
A⟨Lλx.tM⟩ @ u  7→β  A⟨LtM[x ← u]⟩                (β-reduce, CBNeed)
E⟨LxM⟩[x ← A⟨u⟩]   7→ε  E⟨x⟩[x ← A⟨LuM⟩]          (look up variable, not yet value)
E⟨x⟩[x ← A⟨LvM⟩]   7→σ  A⟨E⟨LvM⟩[x ← v]⟩           (linear substitution of value)
```

CBV variants additionally search for values in the argument before β-reducing.

### Graph representation

Terms are translated to well-boxed MELL proof structures (derived from Girard's GoI). Each evaluation strategy uses a different application node type in the graph. The DGoIM state is:

```
(G, p, h, m)
```
where `G` is the current graph, `p` is token position, `h` is token history/data, `m` is rewrite flag (`λ` for trigger rewrites, `!` for pass-only).

### Rewrite transitions (Fig 6)

7 graph rewrite transitions cover: `@`-node firing (create sharing), `!`-box opening (duplicate sub-graph), garbage collection. These correspond exactly to the sub-machine's β/σ/ε steps when the rewrite flag is set.

### Correctness

Theorem (Soundness + Completeness): if the DGoIM terminates on graph `G(t)` then `t` reduces to a value in the given strategy, and vice versa. Proved via weak simulation: each DGoIM sequence weak-simulates a sub-machine sequence.

Theorem (Efficiency): the number of DGoIM transitions is O(|t| · β-steps²), classifying it as "efficient".

## Results

- Call-by-need, LR-CBV, RL-CBV all handled uniformly by the rewrites-first interleaving strategy
- Passes-only = call-by-name (no rewrites, just token traversal)
- Efficiency holds for all three strategies

## Assumptions & limitations

- Restricted to untyped closed terms
- Graph representation is MELL-derived (exponential boxes); not the same as SMC string diagrams of Bonchi et al.
- The journal version (this paper) supersedes arXiv:1703.10027 which covers only call-by-need

## Open questions / things to verify

- How does the MELL graph representation relate to the open hypergraph / hypernet representation in `[ghica-2023-string-diagrams-lambda-calculi]`?
- Can the DGoIM rewrite transitions be expressed as DPO rules on hypernets?

## References to follow up

- Accattoli et al. (2014), *A Strong Distillery* — the efficiency taxonomy this paper uses
- Sinot (2005, 2006), *Token-passing semantics* — basis for sub-machine semantics
- `[muroya-ghica-2017-dynamic-goi-machine]` — conference version (CBNeed only)
- `[ghica-2023-string-diagrams-lambda-calculi]` — hypernet representation, direct successor

## File map

- `alphaxiv.md` — readable full text (LMCS journal version)
- `paper.html` — ar5iv HTML (718 MathML elements, exact equations)
- `src/csl17_journal.tex` — LaTeX source (math backstop), entry point
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
