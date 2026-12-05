# The Dynamic Geometry of Interaction Machine: A Call-by-need Graph Rewriter

**arXiv:** 1703.10027 · **Authors:** Koko Muroya & Dan R. Ghica (2017) · **Source:** see SOURCE.md

## TL;DR

Introduces the **Dynamic GoI Machine (DGoIM)**, an abstract machine that interleaves Girard's Geometry of Interaction token-passing with graph rewriting on well-boxed MELL proof structures. The key insight is that the token trajectory detects redexes, and graph rewriting eliminates them — avoiding repeated token traversal (call-by-name's time cost explosion). The machine implements call-by-need with certified efficiency: the "rewrites-first" interleaving strategy is formally classified as *efficient* in Accattoli's taxonomy via a weak simulation of a Storeless Abstract Machine (SAM).

## When to consult this paper

- When designing a graph-rewriting operational semantics on a hypergraph carrier: the DGoIM's pass/rewrite transition system is a concrete executable specification of λ-calculus reduction on hypergraph-like structures.
- When thinking about the time/space cost trade-off of rewriting strategies in saturation: the "passes-only" vs. "rewrites-first" spectrum maps onto lazy vs. eager saturation strategies.
- As a reference implementation connecting GoI semantics to Geometry of Synthesis (Ghica's GoS compiler), relevant if a hypergraph carrier is extended to digital circuit synthesis.
- When formalising call-by-need or call-by-value reduction inside e-hypergraphs: the SAM (Fig. 5) is the term-level reference machine, and §3.2 gives the graph translation `(·)†`.

## Key contributions

- **DGoIM definition** (§2): a labelled transition system on named well-boxed graphs with states `(G, p, h, m)` — graph, position (edge + direction), history stack, multiplicative stack. Two kinds of transitions: *pass* (token movement, O(1)) and *rewrite* (local graph rewriting, consumes history stack).
- **Well-boxed graphs** (§2.1): MELL proof structures for the multiplicative-exponential fragment, with !-boxes encoding explicit substitution/thunking. Well-boxedness is preserved by all transitions.
- **Rewrites-first strategy** (§2.2, §2.3): `s ↝ₓ s'` = take rewrite transition if possible, else take pass transition. This interleaving yields call-by-need; call-by-name = passes-only; call-by-value = rewrites-first with a different token trajectory.
- **Quantitative efficiency** (§2.3 + §4): DGoIM with rewrites-first is "efficient" (polynomial overhead over the number of β-steps) — matching the standard benchmark for abstract machines (Accattoli et al.).
- **Weak simulation of SAM** (§3): The DGoIM simulates the Storeless Abstract Machine (Fig. 5) for call-by-need. Translation `(·)†` maps SAM configurations to DGoIM states; main theorem (§3, Thm) establishes the weak simulation by case analysis on each SAM rule.

## Method

### States and transitions

State = `(G, p, h, m)` where:
- `G` = named well-boxed graph (MELL proof structure with named nodes)
- `p = (e, d)` = position: edge `e`, direction `d ∈ {↑, ↓}` (up/down)
- `h` = history stack: `ε | Axα:h | Cutα:h | ⊗α:h | ⅋α:h | !α:h | Dα:h | Cₙα:h`
- `m` = multiplicative stack: `ε | l:m | r:m`

Pass transitions `(G,p,h,m) →ₒ (G,p',h',m')` move the token without changing the graph.  
Rewrite transitions `(G,(e,d),h,m) →ₓ (G',(e',d),h',m)` consume history and rewrite a sub-graph.

Seven rewrite transitions (Fig. 4):
1. Cut-Ax annihilation (β-annihilation)
2. Cut-⊗/⅋ step (multiplicative cut elimination)
3. Cut-!/D step (dereliction)
4. Cut-!/Ax step (promotion-axiom)
5. Cut-!/Cₙ₊₁ step (contraction on !-box, n > 0) — copies !-box, label `s`
6. Cut-!/C₁ step (last contraction copy) — label `s`
7. (Not shown in text; implied by the labelling `b`, `s`, `o`)

Rewrite (6) introduces a fresh copy `H≈` of the !-box `H` with new names, and creates C-node families `{C_{g(j)+f⁻¹(j)}}` and `{C_{g(j)+2f⁻¹(j)}}` wired to ?-nodes — the precise definition involves a surjection `f: {0,...,l} ↠ {0,...,m}` and function `g: {0,...,m} → ℕ`.

### The SAM (reference machine, Fig. 5)

Configurations `(t, E)` with `t` a term (with explicit substitutions) and `E` an evaluation context:
```
Terms:    t ::= x | λx.t | t t | t[x ← t]
Values:   v ::= λx.t
Eval ctx: E ::= ⟨·⟩ | E t | E[x ← t] | E⟨x⟩[x ← E]
```
Key transitions (labels b/s/o):
```
(λx.t, E⟨A u⟩)^ctxt  →_b  (t, E⟨A⟨⟨·⟩[x←u]⟩⟩)^term           (β)
(v, E₁⟨E₂⟨x⟩[x←A]⟩)^ctxt  →_s  (v≈, E₁⟨A⟨E₂[x←v]⟩⟩)^ctxt    if x∈FV∅(E₂) (copy)
(v, E₁⟨E₂⟨x⟩[x←A]⟩)^ctxt  →_s  (v,  E₁⟨A⟨E₂⟩⟩)^ctxt          if x∉FV∅(E₂) (gc)
```

### Graph translation `(·)†`

Terms and evaluation contexts are translated to well-boxed graphs. Variables become Ax-C-Cut patterns; λ-abstraction becomes !-boxes; application becomes ⊗-Cut nodes. The number of occurrences of variable `x` determines the arity of the C-node (`C_k` where `k` = multiplicity in FV(t)).

Binary relation `≼` (Def 3.4): `config c ≼ state s` if the DGoIM graph and position matches `c†`.

Main simulation theorem: each SAM step `c →_x c'` is simulated by a finite sequence of DGoIM steps `s →*_x s'` with `c' ≼ s'`.

## Results

- DGoIM with rewrites-first correctly implements call-by-need (Thm via weak simulation of SAM, §3).
- All pass transitions are O(1) time; rewrite transitions (1)–(3) and (7) are O(1); only (4) and (6) have non-constant time cost (proportional to number of doors / !-box size).
- Space: number of nodes grows linearly in number of transitions (only rewrite (6) adds nodes by !-box copying).
- Overall: efficient in Accattoli's taxonomy (polynomial overhead over β-step count).

## Assumptions & limitations

- Only call-by-need is proved efficient; call-by-value is claimed to be a "straightforward exercise" but not proven in this paper.
- The paper assumes the MELL fragment (no additive connectives); extension to richer type theories is left as future work.
- The methodology for efficiency (`Accattoli et al.`) must be adapted because DGoIM uses a finer-grained transition system than the Accattoli framework assumes; the SAM simulation bridge is the technical fix.
- No mechanised proof; proofs are by induction with detailed but manual case analyses.

## Open questions / things to verify

- How does the DGoIM's !-box structure relate to a hypergraph bubble/thunk representation (as in the predecessor prototype, not published)? The two are semantically analogous but syntactically different (GoI uses MELL proof structures; that prototype used open hypergraphs).
- Is there a direct correspondence between DGoIM rewrite transitions and DPO rewrite steps on hypergraphs?
- The e-hyp engine carrier does not model a token trajectory — is this a gap for implementing call-by-need reduction there?

## References to follow up

- **Ghica & Zanasi (2023)** `[ghica-2023-string-diagrams-lambda-calculi]` — hierarchical hypergraph syntax for CCCs; the DGoIM's !-boxes correspond to their abstraction bubbles.
- **Accattoli et al.** (cited as [2,1]) — quantitative analysis taxonomy for abstract machines; required to reproduce the efficiency proof.
- **Girard (1989)** [16] — original GoI paper (linear logic semantics).
- **Ghica (2007)** [12] — Geometry of Synthesis; the high-level synthesis direction this work targets.
- **Sinot interaction nets** [26,27] — alternative interleaving approach that DGoIM generalises.

## File map

- `alphaxiv.md` — readable full text (50KB)
- `paper.html` — ar5iv HTML with 531 exact MathML equations
- `src/arxiv.tex` — main LaTeX source (1666 lines)
- `src/graph.tex` — graph/diagram macro definitions
- `src/picture.tex` — picture environments
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
