---
type: paper
key: abdelaziz-2021-trail
title: "Learning to Guide a Saturation-Based Theorem Prover"
authors: [Abdelaziz, Crouse, Makni]
year: 2021
venue: "arXiv preprint"
arxiv: "2106.03906"
url: "https://arxiv.org/abs/2106.03906"
slug: trail-saturation-scheduler
summary: >
  TRAIL casts scheduling in saturation-based theorem provers as reinforcement
  learning: a neural attention policy selects which inference rule x clause pair
  to process next, learned from scratch with no seed proofs. It beats prior RL
  provers by 19-36% and the state-of-the-art traditional prover E by up to 17% on
  MPTP.
consult_for: >
  Designing a learned scheduler (e.g. one that sets the per-round rule-selection mask)
  — the RL state/action formulation and temperature-decay exploration map onto the
  e-graph saturation scheduling loop.
---
# Learning to Guide a Saturation-Based Theorem Prover (TRAIL)

**Cite as:** Abdelaziz et al. (2021), *Learning to Guide a Saturation-Based Theorem Prover* · **arXiv:** [2106.03906](https://arxiv.org/abs/2106.03906) · **Source:** see `SOURCE.md`

## TL;DR

TRAIL formulates the scheduling problem in saturation-based theorem provers as reinforcement learning: at each step, a neural attention policy selects which inference rule × clause pair to process next. Learns from scratch (random init, no seed proofs). Outperforms prior RL provers by 19–36% and — uniquely — beats the state-of-the-art traditional prover (E in auto mode) by up to 17% on MPTP. Directly models the same processed/unprocessed loop our e-graph saturation scheduler drives.

## When to consult this paper

- **Designing a learned scheduler for the e-hyp engine**: the TRAIL RL formulation (state = processed e-classes + available rule-matches; action = pick one rule-match) maps onto choosing the `int64` rule-selection mask passed to the matcher each round (`docs/SEMANTICS.md` §12).
- **Temperature-based exploration in rule scheduling**: TRAIL §3.5 gives the exact temperature decay formula used to anneal from random exploration to greedy — the same knob as egg's `BackOffScheduler` ban threshold.
- **Reward shaping for saturation**: §3.2 covers three normalization strategies (raw binary, inverse-time, best-of-k) and bounded reward capping — directly applicable when training a scheduler on e-graph saturation traces.
- **GNN representation of logical structure**: §4 (StagedGCN) embeds logical formulas as graphs with topology-aware pooling — the clause graph is analogous to e-class / term-tree structure.
- **Benchmarking against hand-tuned heuristics**: TRAIL's methodology (compare RL vs E auto mode on M2k/MPTP) is the template for evaluating a learned scheduler against a hand-tuned one such as egg's `BackOffScheduler`.

## The RL formulation (§3.1) — mapped to e-hyp engine

TRAIL models saturation as an MDP:

```
State    s_t = (C_t, A_t)
  C_t = set of processed clauses (selected so far)        ≅ current e-graph (all merged e-classes)
  A_t = set of available actions                           ≅ all pending (rule, match) pairs

Action   a_{t,i} = (z_{t,i}, ĉ_{t,i})
  z     = inference rule                                   ≅ a rule of the theory
  ĉ     = clause from unprocessed set                      ≅ a match binding

Reward   r = 1 if proof found, else 0                      ≅ 1 if saturation completes within budget
```

The policy `P_θ(a | s)` learns to score (rule, match) pairs given the current e-graph state.
This is what a learned rule scheduler needs to implement.

## Attention-based policy (§3.4)

The core scoring formula:

```
H = A^T W_a C    where H ∈ R^{M×N}
  A ∈ R^{(2d+|I|)×M}  — action (rule+clause) embeddings stacked
  C ∈ R^{2d×N}        — processed-clause embeddings stacked
  W_a                  — learned bilinear parameter

Score of action i:  P̂_θ(a_{t,i} | s_t) = max_j H_{i,j}   (max-pool over clauses)
```

`H` is a "heat map" of interaction scores between each pending action and each already-processed clause. Max-pooling over the clause axis selects the most relevant processed clause for scoring each action. Final policy = softmax over scores.

**E-hyp engine adaptation:** replace "clauses" with "e-class embeddings" and "actions" with "(rule, match-binding) pairs" — the same bilinear attention then scores which rule-match to apply next given the current e-graph content.

## Temperature-based exploration (§3.5)

```
P_θ(a_{t,i} | s_t) = P̂_θ(a_{t,i} | s_t)^{1/τ} / Σ_j P̂_θ(a_{t,j} | s_t)^{1/τ}
```

- `τ` (temperature) decays over training iterations → high at start (uniform exploration), low at end (greedy).
- Temperature threshold `τ_0`: for step `t < τ_0`, sample; for `t ≥ τ_0`, greedy argmax.
- **Analogy to egg's `BackOffScheduler`**: its match limit / ban threshold is a hard cutoff; TRAIL's temperature is a soft annealing. The temperature schedule is a principled generalization of a binary discard.

## Reward normalization (§3.2)

Three strategies tested:
1. **Raw binary** (baseline): 1 if proof found, 0 otherwise.
2. **Inverse-time normalization**: reward = 1 / (time taken by traditional prover). Harder problems give higher reward when solved faster.
3. **Best-of-k normalization**: normalize by best reward seen across repeated attempts on same problem.

Plus **bounded reward capping**: clamp rewards to a fixed range (hyperparameter) to reduce gradient variance — this is the key stability trick cited from [35].

**For e-hyp engine**: reward = 1 / (rounds to saturation) or 1 / (rules applied) gives a natural difficulty-normalized scheduler reward.

## StagedGCN: graph embedding of logical formulas (§4.2.4)

TRAIL's formula embedder runs GCN in topological-sort order (atoms before compound formulas), so each node's embedding is fully updated before it is used as input to its parents. This respects the DAG structure of logical formulas.

**For e-hyp engine**: cells are already hash-consed as a DAG over canonical source wires (`ehyp/core/_hashcons.py`); a topological GCN over cells is a natural embedding of the current e-graph state for a learned scheduler.

## Key results (§6)

- TRAIL vs RL baselines (M2k): 1808 solved vs 1416 (plCop) and 1350 (rlCop) = **19–22% improvement**.
- TRAIL vs E prover (MPTP): TRAIL solves **17% more** problems — first RL prover to beat a state-of-the-art traditional prover from scratch.
- Bounded reward capping significantly improves training stability (§6.4).
- StagedGCN outperforms standard GCN and bag-of-words embeddings (§6.3).

## Limitations / caveats for e-hyp engine adaptation

- TRAIL operates on FOL clauses (disjunctions of literals); e-graph e-nodes are terms (applications of ops to e-class ids). The GNN structure transfers but the vocabulary doesn't.
- TRAIL's reward is per-problem (did saturation succeed?); e-graph saturation is typically partial (reach a budget, extract). Need a different reward signal — e.g. number of new merges per round, or quality of extracted expression.
- TRAIL learns offline (iterate, collect traces, retrain). An online scheduler (update policy during a single saturation run) is harder — more like AlphaZero self-play.
- The attention matrix `H ∈ R^{M×N}` is O(M×N) per step where M = |unprocessed| and N = |processed|. In a large e-graph saturation, M and N can be O(10^4) — requires approximation (e.g. sparse attention, clustering by rule type).

## Open questions

- Does bounded reward capping (§3.2) help in the e-graph setting where rewards are denser (many small merges per round vs. one binary proof-found signal)?
- Can the attention mechanism be replaced by a simpler per-rule scoring (score each rule independently given the e-graph state) that avoids the O(M×N) cost?
- What is the right "action" granularity: per-rule (coarse: "apply rule R this round"), per-match (fine: "apply rule R at this specific binding"), or per-round-batch?

## References to follow up

- Schulman et al., "Proximal Policy Optimization" (PPO) — the RL algorithm TRAIL uses
- Gilmer et al., "Neural Message Passing for Quantum Chemistry" (MPNN) — GNN baseline
- Hamilton et al., "Inductive Representation Learning on Large Graphs" (GraphSAGE, §4.2.3) — inductive GCN variant used in TRAIL
- Rawson & Reger, "Dynamic Strategy Priority" — traditional saturation scheduler this replaces
- Lample & Charton (2020) — non-RL deep learning for theorem proving (seeded from existing provers, the alternative approach)

## File map

- `paper.html` — primary content (ar5iv HTML, 468 KB)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
