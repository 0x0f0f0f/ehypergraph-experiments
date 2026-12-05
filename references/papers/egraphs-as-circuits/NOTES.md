---
type: paper
key: sun-2024-egraphs-as-circuits
title: "E-Graphs as Circuits, and Optimal Extraction via Treewidth"
authors: [Sun, Zhang, Ni]
year: 2024
venue: "arXiv preprint"
arxiv: "2408.17042"
url: "https://arxiv.org/abs/2408.17042"
slug: egraphs-as-circuits
summary: >
  E-graphs are monotone circuits (e-classes = OR, e-nodes = AND), reducing optimal
  extraction to weighted monotone circuit satisfiability and yielding a
  treewidth-parameterized DP in 2^O(w^2) poly(w,n) time. Seven sound circuit
  simplification rules cut e-graph size and treewidth 40-80% on real benchmarks.
consult_for: >
  When adding an optimal-extraction path (vs greedy extraction), reasoning
  about e-graph treewidth, or implementing pre-extraction simplification.
---

# E-Graphs as Circuits, and Optimal Extraction via Treewidth

**Cite as:** Sun et al. (2024), *E-Graphs as Circuits* · **arXiv:** [2408.17042](https://arxiv.org/abs/2408.17042) · **Source:** see `SOURCE.md`

## TL;DR

E-graphs are monotone circuits (e-classes = OR gates, e-nodes = AND gates, e-node inputs = circuit inputs). This correspondence reduces optimal e-graph extraction to weighted monotone circuit satisfiability, enabling a treewidth-parameterized DP algorithm running in $2^{O(w^2)}\text{poly}(w, n)$ time. Circuit simplification rules (7 heuristics) reduce e-graph size and treewidth 40–80% on real benchmarks, bringing more instances into the tractable regime.

## When to consult this paper

- When adding an **optimal extraction** path to e-hyp engine (vs greedy extraction; see `docs/SEMANTICS.md` §12).
- When reasoning about **e-graph treewidth** or using it to bound extraction complexity.
- When implementing **pre-extraction simplification** (the 7 circuit rules are directly applicable).
- When reading the companion paper [GLP24] (Goharshady–Lam–Parreaux, "Fast and Optimal Extraction for Sparse Equality Graphs"), which shares the same core DP algorithm but works directly on e-graphs without the circuit view.

## Key contributions

- Formal bijection: e-graph extractions ↔ minimal satisfying evaluations of a monotone circuit (Prop 2.6, proved in Appendix A).
- Treewidth-parameterized DP for optimal extraction: $2^{O(w^2)}\text{poly}(w, n)$ — handles cycles by tracking transitive reachability in the bag summary (the one change vs. [KTX17]).
- 7 circuit simplification rules (sound for acyclic-extraction semantics) with empirical evaluation on extraction-gym benchmarks.
- Dataset analysis showing real-world e-graphs have low treewidth (dominated by sparsity, not deeper structural reasons).

## The circuit correspondence (Section 2)

### Definitions (exact from `src/main.tex`)

**Weighted cyclic monotone circuit** $G = (V, E, V_{out}, g, c)$:
- $V_{in} \subseteq V$ = inputs (in-degree 0); $V_{out} \subseteq V$ = outputs
- $g : V \setminus V_{in} \to \{\text{AND}, \text{OR}\}$ = gate type; $c : V_{in} \to \mathbb{R}$ = cost

**E-graph** $\mathcal{G} = (N, \mathcal{C}, \mathcal{E}, \mathcal{C}_{out}, c)$:
- $N$ = e-nodes; $\mathcal{C}$ = partition into e-classes; $\mathcal{E} \subseteq N \times \mathcal{C}$ = directed edges
- An **extraction** $\varphi : \dom(\varphi) \to N$ is a choice function (one e-node per e-class) closed under dependencies; it is **acyclic** if it induces no selected-path cycle.

### The bijection (Proposition 2.6 / Appendix A)

Given $\mathcal{G}$, build monotone circuit $G$ by:
1. For each e-class $C$: create an OR gate $\lor_C$.
2. For each e-node $u$: create an AND gate $\land_u$ and an input $x_u$ with $c(x_u) = c(u)$.
3. Edges (flipping e-graph arrow direction):
$$E = \{(\land_u, \lor_C) : u \in C \in \mathcal{C}\} \cup \{(\lor_C, \land_u) : (u, C) \in \mathcal{E}\} \cup \{(x_u, \land_u) : u \in N\} \tag{$\star$}$$
4. $V_{out} = \{\lor_C : C \in \mathcal{C}_{out}\}$.

The bijection maps extraction $\varphi$ to evaluation $\alpha$ by:
$$\alpha(x_u) = \alpha(\land_u) = \mathbf{1}(\varphi(C) = u), \qquad \alpha(\lor_C) = \mathbf{1}(C \in \dom(\varphi)) \tag{$\dagger$}$$

This bijection **preserves acyclicity and cost** (proved in full in Appendix A).

**Key insight:** An e-class choosing one e-node = an OR gate picking one true child. An e-node being selected = an AND gate whose input and all child-class OR gates are true. Cycles allowed; acyclicity enforced by the summary in the DP.

## The DP algorithm (Section 3)

Built on Prop 4.7 of [KTX17] (acyclic monotone circuits, treewidth DP). The sole extension for cyclic circuits: track transitive reachability in the bag.

**Algorithm sketch:**
1. Add a single AND gate $u_{out}$ with all $V_{out}$ as inputs.
2. Compute a (nice) tree decomposition of the underlying undirected graph of $G$.
3. DP over bags. The **summary** of partial evaluation $\alpha : T_X \to \{0,1\}$ at bag $X$ has three parts:
   - $\alpha|_X$ — the restriction to the current bag.
   - $\text{known}_\alpha|_X$ — whether the truth of each node in $X$ is *deducible* from seen inputs (needed so we don't prematurely drop OR gates whose only unseen child would be forced).
   - $G[\alpha]^+[X]$ — the transitive closure of $G[\alpha]$ restricted to $X$ (tracks which bag vertices are connected, even through forgotten nodes — this is what allows correct acyclicity enforcement).
4. Bag transitions: Leaf (empty), Insert (try 0/1, check validity + acyclicity), Forget (project summary), Join (merge two children agreeing on $X$).
5. At root, output minimum cost evaluation satisfying $\alpha(u_{out}) = 1$.

**Complexity:** $2^{O(w^2)}\text{poly}(w, n)$ where $w$ = treewidth, $n = |V|$. The $w^2$ exponent comes from $O(w^2)$ edges in the transitive closure of the bag subgraph. See [KTX17] or [GLP24] for detailed analysis.

## Circuit simplification rules (Section 4)

Seven heuristic rules, all proved sound for optimal acyclic extraction:

1. **Remove unreachable** — delete nodes with no path to any output.
2. **Contract indegree-one** — if $u$ has indegree 1 (from $v$), contract edge $(v, u)$; new node has $v$'s gate type.
3. **Contract same gate** — if $v$ has outdegree 1 to $u$ and $g(v) = g(u)$, contract (AND/OR associativity).
4. **Same gate no shortcut** — if $(v, u) \in E$ and there is a path $v \to w_1 \to \cdots \to u$ all same gate type, delete direct edge $(v, u)$.
5. **Factoring** — $(w \lor x_1) \land \cdots \land (w \lor x_n) = w \lor (x_1 \land \cdots \land x_n)$; replaces $n$ OR-to-AND edges with a local AND-then-OR gadget, reducing cycles and treewidth. (Only rule that can *increase* circuit size.)
6. **Remove lone OR loops** — if OR gate $u$ is in a cycle $u \to v_1 \to \cdots \to v_n \to u$ through AND gates, the AND gates must be false in any acyclic extraction; delete $v_n$.
7. **Collect variables** — if two inputs $u_1, u_2$ have the same AND-gate out-neighborhood, merge them (they are always both true or both false); new cost = sum of originals.

**Empirical result (extraction-gym benchmark, 288 e-graphs from 7 sources):**

| Source     | avg Δ treewidth | avg Δ\|V\| | avg Δ\|E\| |
|------------|-----------------|------------|------------|
| babble     | -5%             | -64%       | -57%       |
| egg        | -40%            | -72%       | -80%       |
| eggcc-bril | -65%            | -97%       | -96%       |
| flexc      | +1%             | -74%       | -81%       |
| fuzz       | -46%            | -60%       | -73%       |
| rover      | +27%            | -42%       | -72%       |
| tensat     | -23%            | -63%       | -64%       |

eggcc-bril is extreme: 97% node reduction. flexc and rover treewidth doesn't improve (or degrades slightly), likely heuristic decomposition artifacts. Treewidth reduction matters most: [GLP24] reports treewidth-DP beats ILP for treewidth < 10.

## Assumptions & limitations

- Algorithm is **exponential in treewidth** — only practical when $w$ is small (< ~20). Most production e-graphs are too large for exact tree decomposition; approximate decompositions (minimum degree heuristic via "arboretum") are used.
- Treewidth of real e-graphs is low primarily due to **sparsity** (constant avg degree), not because saturation produces structurally tame e-graphs. Random constant-degree graphs have treewidth $\Theta(n)$ — so if avg degree grows, treewidth may not stay low.
- **Additive cost functions only.** Non-additive costs (e.g., a node whose cost depends on its child's cost) break the DP as-is. [GLP24] identified slightly more general criteria, but not general enough for recursive costs.
- Proofs of correctness for the core DP algorithm are deferred to [GLP24] (the authors explicitly omit them).
- No implementation benchmarked against ILP in this paper; see [GLP24] for that comparison.

## Open questions / things to verify

- Can the simplification rules be applied *during* saturation (not just pre-extraction) to keep treewidth low? The authors raise this as future work.
- Is there a saturation strategy that minimizes treewidth (possibly heuristic-specific)?
- How does treewidth evolve across saturation rounds on e-hyp engine workloads?
- The factoring rule (rule 5) is the only one that increases circuit size — worth benchmarking whether it reliably reduces treewidth enough to be worth the size increase.

## Relations to e-hyp engine

Mapping notes written against the predecessor prototype; names below are historical.

- The circuit view doesn't change how we build or saturate e-graphs — only post-saturation extraction.
- The simplification rules 1 (remove unreachable) and 7 (collect variables with same AND-neighborhood) are the most portable to our greedy `extract()`.
- If we add an optimal extractor, the entry point would be: `egraph.get_canonical_frames()` → build the AND/OR circuit → apply simplification → compute tree decomposition (external: `arboretum`) → run DP.
- The companion paper [GLP24] ("Fast and Optimal Extraction for Sparse Equality Graphs", to appear PACMPL 2024) gives the complete implementation + correctness proofs for the same DP and should be read alongside this one.

## References to follow up

- **[GLP24]** Goharshady, Lam, Parreaux — "Fast and optimal extraction for sparse equality graphs." PACMPL 2024. (The companion with proofs and implementation benchmarks.)
- **[KTX17]** Kanj, Thilikos, Xia — "On the parameterized complexity of monotone and antimonotone weighted circuit satisfiability." *Information and Computation* 257:139–156, 2017. (The base algorithm extended here.)
- **[Ste11]** Stepp — PhD thesis proving e-graph extraction is NP-hard.
- **[extraction-gym]** https://github.com/egraphs-good/extraction-gym — benchmark suite used in Section 4.2.
- **[WNW+21]** Willsey et al. — egg paper `[willsey-2021-egg]` (see also `references/repos/egg.md`).

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `paper.html` — arXiv HTML (exact equations via MathML alttext; ~900KB)
- `src/main.tex` — LaTeX source (pipeline TikZ + all math; the authoritative equation source)
- `src/bib.bib` — bibliography
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
