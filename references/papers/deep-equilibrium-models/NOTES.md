---
type: paper
key: bai-2019-deep-equilibrium-models
title: "Deep Equilibrium Models"
authors: [Bai, Kolter, Koltun]
year: 2019
venue: "NeurIPS 2019"
arxiv: "1909.01377"
url: "https://arxiv.org/abs/1909.01377"
slug: deep-equilibrium-models
summary: >
  Instead of unrolling a weight-tied network for L layers, DEQ directly solves
  for the fixed point z* = f_theta(z*; x) via a black-box root-finder (Broyden),
  then backpropagates through it analytically by implicit differentiation. This
  gives O(1) memory regardless of effective depth and a tolerance-based stopping
  criterion replacing the depth hyperparameter.
consult_for: >
  Formalizing saturation (`Carrier.saturate()`) as a fixed-point computation and
  designing a tolerance-based stopping criterion for rule scheduling — the
  theoretical precursor to EqR (arXiv 2605.21488).
---

# Deep Equilibrium Models (DEQ)

**Cite as:** Bai et al. (2019), *Deep Equilibrium Models* · **arXiv:** [1909.01377](https://arxiv.org/abs/1909.01377) · **Source:** see `SOURCE.md`

## TL;DR

Instead of unrolling a weight-tied network for L layers, DEQ directly solves for the fixed point `z* = f_θ(z*; x)` via a black-box root-finder (Broyden's method), then backpropagates through it analytically using implicit differentiation. This yields O(1) memory (regardless of effective depth), a tolerance-based stopping criterion replacing the depth hyperparameter, and competitive or better performance on WikiText-103. Foundational theory underlying EqR (arXiv 2605.21488) and a formalization of the saturation loop as a fixed-point iteration.

## When to consult this paper

- **Formalizing saturation as a fixed-point computation**: §3.1.1 gives the exact root-finding framing — the saturation loop is a fixed-point iteration; DEQ names its convergence criterion precisely.
- **Designing a tolerance-based stopping criterion** for rule scheduling: §5's `ε = √T · 10^{-5}` tolerance (training) / `√T · 10^{-2}` (inference) is the template for an adaptive convergence threshold that replaces a hard node-limit cutoff.
- **Understanding EqR (arXiv 2605.21488)**: DEQ is its direct theoretical precursor — EqR relaxes exact fixed-point convergence to the attractor sense. Read DEQ first.
- **Memory-efficient saturation**: §3.2 shows O(1) memory is achievable when only the fixed point (not the full trajectory) is stored — relevant if we ever want to train a scheduler that backpropagates through a saturation run.
- **Implicit differentiation through saturation** (future): Theorem 1 gives the gradient formula for optimizing any loss through a fixed-point operator — the machinery needed to train a cost model end-to-end through the saturation loop.

## The core formalism

### Fixed-point equation (the DEQ condition)

```
z* = f_θ(z*; x)                       ← the equilibrium
g_θ(z*; x) = f_θ(z*; x) − z* → 0    ← root-finding target
```

**Mapping to e-hyp engine:**

| DEQ concept | E-hyp engine analog |
|---|---|
| input `x` | the initial e-graph + rule set |
| state `z_k` | e-graph state after round `k` |
| update `f_θ(z; x)` | one saturation round: match → apply → rebuild |
| fixed point `z*` | saturated e-graph (no new merges) |
| residual `‖g_θ(z)‖` | number of new merges in the last round |
| root-finding tolerance `ε` | our implicit saturation check (merges == 0) |
| depth L (eliminated) | the `fuel` round budget of `Carrier.saturate` (becomes a convergence criterion, not a hyperparameter) |

### Forward pass: root-finding (§3.1.1)

Rather than iterating `z_{k+1} = f_θ(z_k; x)` naively, DEQ uses quasi-Newton (Broyden) steps:

```
z^{[i+1]} = z^{[i]} − α · B · g_θ(z^{[i]}; x)
```

where `B` is a low-rank approximation of the inverse Jacobian `J_{g_θ}^{-1}` updated by Sherman-Morrison at each step. Broyden converges faster than naive fixed-point iteration when the Jacobian is well-conditioned.

**For e-hyp engine**: Broyden's acceleration = smarter rule scheduling. Instead of applying all rules uniformly each round, a scheduler that prioritises rules where the "Jacobian" (marginal effect on new merges) is largest converges faster. This is the theoretical grounding for learned schedulers (TRAIL, EqR).

### Backward pass: implicit differentiation (Theorem 1, §3.1.2)

```
∂ℓ/∂(·) = −(∂ℓ/∂z*) · (J_{g_θ}^{-1}|_{z*}) · (∂f_θ(z*; x)/∂(·))
```

Key: the gradient only requires `z*` (the fixed point) and a single Jacobian solve — not the full unrolled computation graph. This gives O(1) memory backprop through infinite depth.

**For e-hyp engine**: if we want to train a cost model or rule-priority model by backpropagating a loss (e.g., extracted-term quality) through the saturation process, Theorem 1 gives the gradient formula without storing intermediate e-graph states.

### Universality (Theorem 2, Appendix B)

A single DEQ "layer" (one `f_θ`, applied until convergence) can represent any composition of multiple DEQ modules with different parameters. Formally: stacking two root-finders `RootFind(g^v; RootFind(g^f; x))` equals a single `RootFind(g^Γ; x)` with `Γ_Θ` that concatenates both state spaces.

**For e-hyp engine**: one saturation round operator applied repeatedly is as expressive as any fixed sequence of different round operators — an argument for a single weight-tied saturation loop.

### Stopping criterion (§5)

```
Training tolerance:   ε = √T · 10^{-5}   (tight; many Broyden steps)
Inference tolerance:  ε = √T · 10^{-2}   (relaxed; fewer steps, same accuracy)
```

The gap between training and inference tolerances means: **you can run fewer iterations at inference without sacrificing much accuracy**. This is the analogue of scheduler cutoffs such as egg's BackoffScheduler, which trade saturation completeness for speed.

## Key results (§5.2)

On WikiText-103 word-level language modeling:
- DEQ-Transformer matches or beats weight-tied Transformer-XL with **88% less memory**.
- Performance competitive with non-weight-tied models of the same parameter count.
- Broyden's method converges in ~27 steps (vs. the 12–18 "effective layers" typical unrolling uses).

## Limitations / caveats for e-hyp engine

- DEQ requires the update operator `f_θ` to be **contractive** near `z*` (Banach fixed-point theorem) for convergence guarantees. Saturation is monotone (e-classes only merge, never split), but monotonicity alone guarantees neither termination (rules can grow the e-graph without bound) nor a convergence rate.
- The Jacobian solve requires differentiability of `f_θ`. E-graph merges are discrete and non-differentiable — Theorem 1's backward pass doesn't directly apply. A subgradient or surrogate approach would be needed.
- DEQ assumes a single fixed point; e-graph saturation may have multiple saturated forms (non-confluence), analogous to multiple attractors in EqR §4.2(b).

## Relationship to other scheduler references

| Paper | Relationship |
|---|---|
| EqR (arXiv 2605.21488) | Directly cites and extends DEQ; relaxes exact fixed point to attractor |
| TRAIL (arXiv 2106.03906) | Learns which action to take at each step (RL); DEQ learns to find the fixed point directly |
| DEQ (this paper) | Foundational: formalizes fixed-point iteration as a first-class computational model |

The three papers form a progression: DEQ (what a fixed point is) → EqR (what happens when fixed points are approximate / multiple) → TRAIL (how to learn which steps to take to get there).

## References to follow up

- Broyden (1965) — quasi-Newton root-finding (the forward-pass solver)
- Banach fixed-point theorem — convergence guarantee for contractive `f_θ`
- Graves (2016), "Adaptive Computation Time" — the halting mechanism EqR adopts from DEQ's tolerance idea
- Bai et al. (2020), "Multiscale DEQ" — hierarchical extension (same authors)
- Winston & Kolter (2020), "Monotone Operator Equilibrium Networks" — DEQ with guaranteed convergence via monotone operators

## File map

- `paper.html` — primary content (ar5iv HTML, 1.0 MB)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
