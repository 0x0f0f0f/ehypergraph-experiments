---
type: paper
key: huang-2026-eqr-attractor-reasoning
title: "Equilibrium Reasoners: Learning Attractors Enables Scalable Reasoning"
authors: [Huang, Geng, Kolter]
year: 2026
venue: "arXiv preprint"
arxiv: "2605.21488"
url: "https://arxiv.org/abs/2605.21488"
slug: eqr-attractor-reasoning
summary: >
  Weight-tied iterative reasoning models work because they learn task-conditioned
  attractors whose fixed points are valid solutions; randomized initialization and
  noise injection shape that landscape, and ACT halts early on convergence for 17x
  fewer evaluations at near-identical accuracy.
consult_for: >
  Designing a learned halting criterion for a backoff-style rule scheduler (ACT
  as adaptive analog of ban-on-threshold) and classifying saturation failure
  modes via the four attractor-landscape modes.
---

# Equilibrium Reasoners: Learning Attractors Enables Scalable Reasoning (EqR)

**Cite as:** Huang et al. (2026), *Equilibrium Reasoners* · **arXiv:** [2605.21488](https://arxiv.org/abs/2605.21488) · **Source:** see `SOURCE.md`

## TL;DR

Iterative weight-tied reasoning models (HRM/TRM-style) work because they learn *task-conditioned attractors*: stable regions in latent space whose fixed points correspond to valid solutions. Two task-agnostic interventions — randomized state initialization (RI) and noise injection (NI) — shape the attractor landscape to make correct solutions reachable and stable. ACT (adaptive computation time) then halts early when convergence is detected, yielding 17× fewer evaluations at near-identical accuracy. The framework provides a principled vocabulary for analyzing when iterative computation (including e-graph saturation) scales and when it doesn't.

## When to consult this paper

- **Designing a learned halting criterion for a backoff-style rule scheduler** (as in egg): §6.3 / ACT is the direct reference — a learned halting head detects convergence to an attractor and stops early, the adaptive analog of a ban-on-threshold rule.
- **Classifying saturation failure modes**: §4.2's four landscape modes map onto why a theory fails to saturate within budget — use them as a diagnostic vocabulary.
- **Breadth-scaling for rule scheduling**: §5–6 show that multiple random restarts (breadth) + more iterations (depth) are complementary — relevant to portfolio scheduling across rule orderings.
- **Training a scheduler from saturation traces**: §3's construction path (feedforward → weight-tied → hierarchy → ACT) is the blueprint for building a learned scheduler progressively.
- **Understanding the fixed-point ↔ saturation analogy**: §4.1 explicitly relaxes exact fixed-point convergence to a weaker attractor sense — the same relaxation a practical saturation loop uses (stop when a round adds no new merges, or on a budget, rather than at a proven fixed point).

## The attractor framework (§4)

The core model:

```
State update:   z_{k+1} = f_θ(z_k; x)        (weight-tied, same f every iteration)
Convergence:    ||f_θ(z; x) - z||  →  0       (residual as convergence diagnostic)
Attractor:      stable long-run outcome of the learned dynamics (not necessarily exact fixed point)
```

**Mapping to e-graph saturation:**

| EqR concept | E-hyp engine analog |
|---|---|
| latent state `z_k` | e-graph state after round `k` (eclasses + hashcons) |
| update operator `f_θ` | one saturation round: match → apply → rebuild |
| fixed point / attractor | saturated e-graph (no new merges possible) |
| residual `‖f_θ(z) − z‖` | number of new merges in the last round |
| task metric alignment | does the extracted term match the optimization objective? |
| depth scaling (more iterations) | more rounds (`max_rounds` ↑) |
| breadth scaling (multiple restarts) | portfolio: run with different rule orderings or subsets |

## Four landscape modes (§4.2) — diagnostic vocabulary for saturation

Each mode predicts when more compute helps and what to do about it:

**(a) No correct attractor** — all reachable fixed points decode to wrong answers.
- E-graph analog: the rule set is *incomplete* for the goal (can't derive the target equality).
- Remedy: add rules, not compute. More rounds won't help.

**(b) Correct and spurious attractors coexist** — a correct fixed point exists but inference lands on a wrong one.
- E-graph analog: *non-confluence* — different rule orderings produce different normal forms; an e-graph avoids this by merging all equivalents, but extraction can still pick a spurious optimum if the cost model is wrong.
- Remedy: breadth scaling (restart from different rule orderings); improve cost function.

**(c) Correct but hard to reach** — the correct attractor has a narrow basin.
- E-graph analog: the rule set is complete but converges slowly (e.g., AC rules need many rounds to close).
- Remedy: both breadth and depth help; redesign rule ordering / scheduler priority.

**(d) Well-aligned landscape** — residual decay tracks task-error reduction; depth reliably refines.
- E-graph analog: saturation is efficient — each round makes measurable progress and the best-cost term improves monotonically.
- Remedy: this is the happy case; focus on reducing per-round cost.

## ACT: adaptive computation for early stopping (§6.3)

The key result:

```
Depth D=1024, no ACT:  Avg. NFE = 1024.0,  accuracy = 96.1%
Depth D=1024, + ACT:   Avg. NFE =   58.7,  accuracy = 95.3%   (17.4× fewer evaluations)
```

ACT mechanism: a lightweight "halting head" reads the current latent state and outputs a per-step halting probability. Once halted, the sample is removed from the batch queue; unresolved samples continue. Training uses differentiable halting (REINFORCE or similar).

**For a backoff-style scheduler**: egg's backoff scheduler applies a *hard* halting rule (ban a rule once it matches more than a threshold). ACT would replace this with a *learned soft* halting signal conditioned on the current e-graph state. The 17× reduction in evaluations is the paper's figure, not a measured e-graph speedup.

## Landscape-shaping interventions (§5)

Two task-agnostic training techniques:

1. **Randomized state initialization (RI)**: sample `z_0` from a distribution rather than a fixed point. At inference, sample multiple `z_0` and take majority vote (breadth scaling).
   - E-graph analog: vary the initial rule ordering or rule subset across parallel saturation runs; merge the results.

2. **Noise injection (NI)**: add small perturbation at each iteration step `z_{k+1} = f_θ(z_k + ε_k; x)`. Prevents premature trapping in spurious attractors; broadens exploration as budget grows.
   - E-graph analog: occasionally apply a "wildcard" rule outside the current priority order; prevents the scheduler from permanently ignoring productive rules.

**Results**: RI+NI raises Maze accuracy 44.9% → 82.2%, Sudoku 84.8% → 86.4% without extra inference compute.

## Construction path: feedforward → EqR (§3, §6.1)

The ablation table (Tab. 2) on Sudoku-Extreme:

| Model | Accuracy |
|---|---|
| Feedforward baseline | 2.6% |
| + weight-tying | 32.6% |
| + long unrolls (depth scaling) | 74.7% |
| + hierarchical recurrence | ~76% |
| + ACT | 84.8% |
| + RI + NI (EqR) | 86.4% |
| EqR + 40,000 equivalent layers | >99% |

Weight-tying is the critical step (2.6% → 32.6%). Analogy: the *same* rule set applied repeatedly (weight-tied) is more powerful than a single-pass rewriter.

## Limitations / caveats

- Paper operates on *continuous* latent states; e-graph states are discrete (eclass IDs, hash-consed nodes). The attractor framework applies conceptually but the gradient-based training machinery doesn't transfer directly.
- The halting head is trained jointly with the base model; in e-hyp engine, the scheduler would need to be trained offline (on saturation traces) or online via RL (cf. TRAIL `[abdelaziz-2021-trail]`, arXiv 2106.03906).
- "Breadth scaling" in EqR = multiple independent trajectory samples; in e-graphs, multiple restarts can't be merged without additional union steps. The analog is portfolio scheduling with shared merge, not independent sampling.
- Results are on synthetic combinatorial tasks (Sudoku, Maze). Generalization to symbolic rewriting workloads is an open question.

## Open questions

- Can the residual `‖z_{k+1} − z_k‖` (= number of new merges per round) serve as a reliable convergence diagnostic for early stopping, without a learned halting head?
- Do the four landscape modes (§4.2) predict saturation performance across theories? E.g., does an AC theory land in mode (c) (slow basin) while a ring theory lands in (d) (fast convergence)?
- Can RI's random initialization idea be applied to rule ordering — e.g. sampling different rule masks / priority permutations and keeping the best-cost extract?

## References to follow up

- Wang et al. (2025) — Hierarchical Reasoning Model (HRM); the base architecture EqR extends
- Jolicoeur-Martineau (2025) — Tiny Recursive Model (TRM); the other baseline
- Bai et al. (2019) — Deep Equilibrium Models (DEQ); the theoretical precursor (exact fixed-point training)
- Graves (2016) — Adaptive Computation Time (ACT); the original differentiable halting mechanism
- Abdelaziz et al. (2021), arXiv 2106.03906 — TRAIL `[abdelaziz-2021-trail]`; RL-based learned scheduler for saturation ATPs

## File map

- `paper.html` — primary content (arXiv HTML, 670 KB)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
