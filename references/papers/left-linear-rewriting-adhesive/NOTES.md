# Left-Linear Rewriting in Adhesive Categories

**arXiv:** 2407.06181 · **Authors:** Baldan, Castelnovo, Corradini & Gadducci (2024) · **Source:** see SOURCE.md

## TL;DR

Extends DPO rewriting theory from (fully) M-linear rules to **left M-linear** rules — where, per Def 2.7, a rule `ρ=(l:K→L, r:K→R)` requires only the **left** leg `l∈M` (mono) and is M-linear iff `r∈M` too. The new expressive power is that the **match `m:L→G` may be non-injective** (classic DPO uses mono matches), and it is the non-injective match that identifies/merges nodes of `G` — the analogue of e-class union. Introduces a novel notion of independence for left-linear rules, identifies well-switching rewriting systems as the right class where Church-Rosser holds, and proves globality of independence, consistency of switching, and canonical form for equivalence proofs. Explicitly connects left-linear rewriting to e-graphs (merging = equivalence class collapse).

## When to consult this paper

- When reasoning about DPO rewriting on e-hypergraphs where merging/union is needed
- When considering rules that fuse/merge e-classes in a DPO-style rewriting layer (none is shipped in the e-hyp engine)
- For the explicit connection between DPO merging and e-graph union (§1, mentioned explicitly in the paper)
- When reasoning about concurrency / confluence of the rewrite systems in `ehyp/theories/`

## Key contributions

- **Left-linear rules:** rules `L ←l K →r R` where the match `m : L → G` need not be injective (nodes can be merged/identified)
- **New independence characterisation:** standard sequential independence (`d₁ ⊗ d₂` factorisation via pullback) fails for left-linear rules; new axiomatic notion of **switchability** introduced
- **Well-switching rewriting systems:** subclass where every pair of independent steps has a unique switch; captures all "nice" left-linear systems
- **Church-Rosser theorem** for well-switching systems: independent steps can always be swapped, uniquely
- **Globality of independence** (weakened form): independence is preserved under switching, up to disjunctive causality
- **Consistency of switching:** the result of repeatedly switching independent steps is independent of switch order

## Method

### Linear vs left-linear

A DPO rule `ρ = (l: K→L, r: K→R)` in an M-adhesive category is (**Def 2.7**):
- **left M-linear** if `l ∈ M` — the **left** leg `l: K→L` is mono (the paper's default rule class)
- **M-linear** (fully linear) if `r ∈ M` **too** (both legs mono)

> Left-linearity is about the **left** leg `l` being mono (Def 2.7), which agrees with Bonchi III
> (`[bonchi-2022-string-diagrams-iii]`: "left-linear if `K→L` mono"). The merging / e-class-union
> power comes **not** from the legs but from allowing the **match `m: L→G` to be non-injective**
> (classic DPO uses mono matches); the non-injective match is what identifies nodes of `G`.

A direct derivation `G →[ρ,m] H` requires:
1. A match `m : L → G` (non-injective allowed)
2. Pushout complement: pushout `K → D` and `D → G` along `l ; m`
3. Pushout: `D → H` and `R → H` along `r`

### Coffee example (running example, §1)

Rules ρ_w, ρ_b, ρ_r model adding sugar to coffee. ρ_w merges the sugar node into the coffee node (non-injective match). Key observations:
- ρ_w and ρ_b seem independent (either order works), but after ρ_w, ρ_b applies with a non-injective match
- Standard independence characterisation fails: there can be multiple ways to switch ρ_w; ρ_b

### Switchability (new notion)

Standard independence: `(d₁, d₂)` are sequentially independent if there exist `f : R₁ → G₂` and `g : L₂ → D₁` making appropriate squares commute. For linear rules this implies a unique switch.

For left-linear rules this fails: multiple switches may exist or uniqueness may fail. This motivates the new axiomatic notion of switchability, characterising when steps can be exchanged without ambiguity.

### Well-switching systems

A left-linear rewriting system is **well-switching** if every pair of sequentially independent direct derivations has exactly one switch. Key results:
- Linear rewriting systems are well-switching (sanity check)
- Many natural graph-rewriting systems over standard adhesive categories are well-switching
- "Strong enforcing" rewriting systems (Appendix B) are a sufficient condition for well-switching

### Main theorems

**Church-Rosser (Thm 3.X):** In a well-switching rewriting system, if `G →[ρ₁] G₁` and `G →[ρ₂] G₂` are independent, then there exists `H` with `G₁ →[ρ₂'] H` and `G₂ →[ρ₁'] H`.

**Globality of independence (weakened):** if `(d₁, d₂)` are independent and we switch them, then `(d₁', d₂')` are again independent (but may have additional "disjunctive" causal dependencies introduced by merging).

**Consistency of switching:** switching sequences between equivalent derivations have a canonical form; the result is independent of the order switches are applied.

### Connection to e-graphs

The paper explicitly notes (§1):

> "A similar mechanism is at the core of e-graphs (equality graphs), used for rewrite-driven compiler optimisations: rather than merging nodes corresponding to equal expressions, the idea — conceptually and, as we will see, also mathematically similar — is to maintain an equivalence over the nodes."

This connection is mathematical: left-linear matches produce the same algebraic structure (kernel pair / pushout along a non-injective map) as e-class union.

## Results

- Church-Rosser holds for well-switching systems (a strictly larger class than linear systems)
- Globality of independence: holds in weakened form (disjunctive causality from merges)
- Canonical equivalence proofs: recover for well-switching systems, giving a sound basis for concurrency theory

## Assumptions & limitations

- Works in the general M-adhesive framework, but well-switching is a condition that must be checked per system
- The weakened globality property (disjunctive causality) makes some concurrency results more complex than the linear case
- NACs (Negative Application Conditions) not covered in this paper

## Open questions / things to verify

- Can rewriting on e-hypergraphs be phrased with linear or left-linear rules? If left-linear, do they form a well-switching system?
- Can the e-graph union step be modelled directly as a left-linear DPO rule, and if so, does the resulting system satisfy well-switching?
- How does left-linear DPO interact with the convex-match condition in `[bonchi-2022-string-diagrams-ii]`?

## References to follow up

- Corradini et al. (1997), *Algebraic approaches to graph transformation* — the classical DPO foundations
- `[biondo-2025-eggs-adhesive]` — proves EGGs are M-adhesive; left-linear rules directly relevant
- `[castelnovo-2022-adhesivity-hierarchical-graphs]` — M,N-adhesivity criterion; prerequisite for applying this paper's results to hierarchical hypergraphs
- `[bonchi-2022-string-diagrams-iii]` — confluence without left-linearity (linear case); complementary

## File map

- `alphaxiv.md` — readable full text
- `src/main.tex` — LaTeX source (3267 lines), math authority (ar5iv failed)
- `src/Figure/` — diagram figures
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
