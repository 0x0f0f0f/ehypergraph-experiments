---
type: paper
key: bonchi-2022-string-diagrams-iii
title: "String Diagram Rewrite Theory III: Confluence with and without Frobenius"
authors: [Bonchi, Gadducci, Kissinger, Sobociński, Zanasi]
year: 2022
venue: "arXiv preprint (ESOP 2017 conference version expanded)"
arxiv: "2109.06049"
url: "https://arxiv.org/abs/2109.06049"
slug: string-diagram-rewrite-iii
summary: >
  Proves that confluence of terminating DPOI (DPO with interfaces) rewriting is
  decidable via critical pair analysis — analogous to Knuth-Bendix for term rewriting.
  For SMTs with Frobenius structure (Part I), the standard critical pair check applies
  directly. For generic SMTs without Frobenius (Part II, convex DPOI), introduces
  left-connectedness as a sufficient condition and path joinability as a necessary-and-
  sufficient condition for finitely-checkable local confluence.
consult_for: >
  When implementing a confluence checker for string diagram rewriting systems or DPO
  rewriting; when critical pair enumeration is needed (see the
  critical-pair-enum-string-diagrams paper); when reasoning about decidability
  of confluence for equality saturation rules interpreted as DPOI rewrites.
---
# String Diagram Rewrite Theory III: Confluence with and without Frobenius

**arXiv:** 2109.06049v2 · **Authors:** Bonchi, Gadducci, Kissinger, Sobociński, Zanasi (2022) · **Source:** see `SOURCE.md`

## TL;DR

The final paper in the SDRT series. Shows that **confluence of terminating DPOI rewriting is decidable** by critical pair analysis — the Knuth-Bendix property holds for interface-preserving rewriting where it fails for bare DPO. Applies this to string diagrams both with Frobenius (Part I's hypergraph setting) and without (Part II's convex DPOI setting), giving two decision procedures: one via left-connectedness (sufficient), one via path joinability (necessary and sufficient for generic SMTs).

## When to consult this paper

- Implementing critical pair enumeration for string diagram / DPOI rewriting (see `critical-pair-enum-string-diagrams/` which explicitly cites this).
- When work on DPO e-hypergraphs (Tiurin et al.) reaches the confluence/decidability layer.
- Checking whether a proposed rewriting system is confluent: left-connectedness test is the fast path.

## Key contributions

- **Theorem 3.1 (Main):** A terminating DPOI system in an adhesive category is confluent iff all its pre-critical pairs are joinable. This is the graph-rewriting Knuth-Bendix theorem.
- **Contrast with Plump (undecidability for DPO):** Plump's counterexample uses objects with empty interface (J = 0); DPOI fixes this because the interface J acts as "variables" preventing the ambiguous collapse.
- **Critical pair analysis for Frobenius SMTs (§4):** Applies Thm 3.1 directly to the hypergraph correspondence from Part I. Proves the non-commutative bimonoid rewriting system (shown terminating in Part II) is also confluent.
- **Left-connectedness (§5.4, sufficient condition):** If every left-hand side of every rule is left-connected (no path from outputs to inputs in the image of L), any match is automatically convex — sidesteps non-local issues of generic convex rewriting. Yang-Baxter rule enjoys this.
- **Path joinability (§5.5, necessary-and-sufficient for generic SMTs):** Formally adjoins path-extension generators to the theory; checking finitely many path-extended critical pairs suffices to determine local confluence in any context despite non-local convexity constraints.

## Method

### DPOI rewriting

A **DPO rule** is a span $L \xleftarrow{} K \xrightarrow{} R$ in an adhesive category $\mathbf{C}$. A **DPOI step** additionally fixes an interface $J$ and a morphism $J \to G$:

```
L <-- K --> R
|           |
G <-- C --> H
      ^
      |
      J
```

The interface $J$ is preserved by each rewriting step. Standard DPO = DPOI with $J = 0$ (empty interface).

### Critical pairs for DPOI

A **pre-critical pair** $H_1 \leftarrow S \rightarrow H_2$ arises when two rules $R_1, R_2$ both match into $S$ with $[f_1, f_2] : L_1 + L_2 \to S$ epi (the patterns overlap). It is **joinable** if there exists $W$ with $H_1 \twoheadrightarrow^* W \leftarrow^* H_2$.

A **parallel pair** (both rules match into disjoint parts of $S$) is always joinable — so only genuinely overlapping critical pairs matter.

### Decidability

Plump showed confluence of terminating DPO over $\mathbf{Hyp}_\Sigma$ is undecidable. The DPOI fix: critical pairs now carry interfaces, and with interfaces the counterexample collapses because the interface nodes force distinct eclass identities. The decidability proof proceeds by showing:
1. There are finitely many critical pairs (up to iso) for a finite rule system.
2. Joinability of each is decidable (rewriting terminates by assumption).
3. All critical pairs joinable ⟺ locally confluent ⟺ confluent (by Newman's lemma).

### Left-connectedness

A rule $L \leftarrow K \rightarrow R$ is **left-connected** if in any match $m: L \to G$ into a monogamous acyclic hypergraph, no directed path exists from an output of $m(L)$ to an input of $m(L)$ in $G$. Equivalently: the LHS itself has no such internal paths. For left-connected systems, every match is convex, so the generic SMT (Part II) theory reduces to the Frobenius case.

### Path joinability (generic SMTs)

For non-left-connected systems: formally adjoin "path generators" $p_{n,m}: n \to m$ representing wires. A critical pair is **path-joinable** if it is joinable after adding finitely many such generators to the signature. This accounts for contexts that introduce paths which can break convexity of existing matches.

## Results

- Non-commutative bimonoid rewriting system: confluent (and terminating, from Part II) — proven via left-connectedness.
- Simple SMT example (§6.2): not left-connected but path-joinable — proven confluent by path joinability check.
- Practical: Yang-Baxter rule is left-connected despite generating infinitely many critical pairs in the Frobenius setting — the DPOI formulation contains them.

## Assumptions & limitations

- Decidability requires *termination* as hypothesis — the paper does not give termination proofs (those are in Part II).
- Path joinability gives local confluence; global confluence then follows from termination + Newman's lemma.
- "Necessity" of path joinability comes with a caveat (discussed at end of §5.5): path-joinability is necessary for local confluence under an additional assumption on the critical pair.
- The result holds for DPOI in generic adhesive categories under mild computability assumptions, not just $\mathbf{Hyp}_\Sigma$.

## Relationship to other SDRT papers

- **Part I** `[bonchi-2022-string-diagrams-i]`: SMTs with Frobenius ↔ labelled hypergraphs (1-to-1 correspondence).
- **Part II** `[bonchi-2022-string-diagrams-ii]`: Generic SMTs without Frobenius ↔ monogamous acyclic hypergraphs + convex DPOI; termination results.
- **Part III** (this paper): Confluence for both settings.

## Open questions / things to verify

- Whether path joinability extends to e-hypergraphs (Tiurin et al.) directly or requires modification.
- Formal connection to DPO with application conditions (cited as future work in §1).
- Whether critical pair analysis in the e-hyp engine can exploit DPOI structure — its rules are carrier patterns matched by a conjunctive-query join (`docs/SEMANTICS.md` §11), not DPOI spans, but the DPO/DPOI analogy may inform rewrite scheduling.

## References to follow up

- `[bonchi-2022-string-diagrams-i]`, `[bonchi-2022-string-diagrams-ii]` — Parts I and II.
- `[tiurin-2024-e-hypergraphs]` — E-hypergraphs (arXiv 2406.15882), the DPO extension with e-graph-style equality.
- `critical-pair-enum-string-diagrams/` — also in this collection; builds directly on this paper.

## File map

- `alphaxiv.md` — full readable text
- `src/part3-confluence_final.tex` — main TeX entry point
- `src/part3source-revised/` — sectioned source (Background.tex, confluence.tex, confluenceNonconn.tex, convexity2.tex, appendixExtraProofs.tex)
- `src/figures/` — ~80 TikZ diagram files
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
