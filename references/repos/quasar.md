---
type: repo
key: quasar
name: Quasar
title: "Quasar: Equality Saturation for Quantum Circuit Optimization (code artifact)"
authors: [Yang, Raun, Tao, Gu]
year: 2026
venue: "PLDI 2026"
repo_url: "https://github.com/VeriGu/Quasar"
doi: "10.5281/zenodo.19035846"  # concept DOI (all versions); latest version 10.5281/zenodo.19571754
paper: yang-2026-quasar-eqsat-quantum
fetch: "python3 scripts/fetch_references.py --repos --only quasar"
entry_points:
  - "seq-eg/entry.py"
  - "seq-eg/rules.txt"
  - "seq-eg/rule_solver.py"
  - "seq-eg/extractor.py"
  - "seq-eg/optimize.py"
  - "dag-eg/"
summary: >
  PLDI 2026 quantum circuit optimizer built on equality saturation: an e-graph
  compactly represents an exponential space of equivalent circuits and the optimal
  one is extracted, avoiding the phase-ordering problem of sequential rewriters. Four
  techniques — (1) atomic rule inference (65 atomic rules from gate semantics → 3,067
  pairwise → 9,044 raw), (2) dual e-graphs (DAG-EG in Rust/egg for structure + Seq-EG
  in Python/egglog for sequential reordering), (3) scheduled equality saturation
  (escalating step budgets), (4) ILP-based sequence reordering of commuting gates.
  Input/output OpenQASM (IBM native set: X, SX, RZ, CX). Reports fewer 2-qubit (CX)
  gates than Quartz, Qiskit, tket, Queso, GuoQ/Quarl across 176 benchmarks.
consult_for: >
  A practical e-graph quantum-circuit optimizer and a baseline for comparison with the
  e-hyp engine's ZX doctrine (ehyp/theories/zx.py, partial). Many of its 9,044 rules
  correspond to structure a ZX doctrine with canonizers is designed to absorb: gate
  cancellation → involution/σ-fold; RZ(θ1);RZ(θ2)=RZ(θ1+θ2) → SpiderFusion +
  phase-on-value; gate commutation → cocommutative spider legs (AC) + the native
  string-diagram DAG; Clifford/SX-RZ identities → ZX Clifford normal form; CX braiding
  → Hopf/bialgebra/copy. Whether that absorption is sound and reaches Quasar's results
  is untested: soundness is established only for the cartesian, coarity-1 fragment.
---

# Quasar — Equality Saturation for Quantum Circuit Optimization (PLDI 2026)

The code artifact of `[yang-2026-quasar-eqsat-quantum]` (Yang, Raun, Tao & Gu, PLDI
2026, doi:10.1145/3808254) — the paper's notes are at
`references/papers/quasar-eqsat-quantum-circuits/NOTES.md` (read them first for the method).
This overlay covers the repository: the actual rule files, drivers, and how to run it (README +
`seq-eg/` tree read 2026-07-09). Upstream ships no license file. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only quasar` (into `references/repos/quasar/`, gitignored; pinned in `references/repos.toml`).

**Rule-count note:** the paper reports **40 atomic rules distilled from 22,546** synthesized
(Quartz + qeso), config `B_Q=4, B_S=3` (§4, Table 2). The current repo `seq-eg/` README
instead advertises **65 atomic → 3,067 pairwise → 9,044 raw** — a later/different rule
suite (or a superset config). Treat 40←22,546 as the paper's headline; audit `rules.txt`
for the repo's live numbers. Either way: dozens-to-thousands of explicit gate identities,
vs the handful of laws in the e-hyp engine's ZX doctrine plus its canonizers.

## TL;DR

Quasar optimizes quantum circuits by equality saturation: build an e-graph of
gate-equivalent circuits, saturate under a large rule set, extract the min-CX circuit.
It reports the best 2-qubit gate counts among the e-graph optimizers it compares with
(Quartz/Qiskit/tket/Queso/GuoQ). It reaches that with **two separate e-graph backends** (egg for the DAG view,
egglog for the sequential view), a **9,044-rule** set mechanically inflated from 65
atomic gate identities, **scheduled** saturation, and a bolt-on **ILP** pass for
commuting-gate reordering.

## When to consult this

- When benchmarking or motivating the e-hyp engine carrier as a quantum-circuit
  optimizer — Quasar is the baseline for comparison, on the same 176 QASM benchmarks.
- When weighing absorbing structure into canonizers against firing explicit rules:
  Quasar's rule growth (65 → 3,067 → 9,044) is the cost of firing structure a plain
  egg/egglog e-graph cannot absorb. The e-hyp engine's ZX doctrine is designed to
  absorb the AC/Clifford structure into canonizers + the enriched union-find, so that
  most of those rules need not be stated (not yet validated on circuits).
- When designing the `discopy.quantum.zx` → carrier lowering + a `circuit` doctrine.

## Architecture (what to compare against)

| Quasar component | e-hyp engine analogue |
|---|---|
| e-graph of equivalent circuits | the one carrier (coarity-1 = terms, higher = the string-diagram DAG) |
| DAG-EG (egg, Rust) + Seq-EG (egglog, Py) | one carrier — no dual representation, no cross-engine bridge |
| 65 atomic → 9,044 raw rules | ZX doctrine (`ehyp/theories/zx.py`, partial) + canonizers (`ehyp/core/_canonizer.py`) |
| gate cancellation `x;x=∅` | involution absorption (`Supply.involutions`, ℤ/2 σ-fold) |
| `RZ(θ1);RZ(θ2)=RZ(θ1+θ2)` fusion | `SpiderFusion` + phase-on-value |
| gate commutation `x qc; x qt` | cocommutative spider legs (`WireSymmetry.Symmetric`, AC) + the native DAG |
| Clifford / SX-RZ identities | ZX Clifford normal form (van der Wetering; `[vandewetering-2020-zx-calculus]`) |
| CX braiding | `HOPF` / `BIALGEBRA` / `COPY` (`ehyp/theories/zx.py`) |
| colour never a rule | colour-on-σ: Z/X ride the UF sign, never enter the op key |
| ILP sequence reordering | AC canonizer + DAG congruence (partial); no ILP analogue |
| scheduled saturation | fuel + `mask`-reweighted scheduling (SEMANTICS §12) |
| extract min-CX (ILP + custom) | min-cost extraction (quantale cost model, SEMANTICS §12) |
| no proof certificate | proof rows (`ehyp/core/proof.py`); the Lean export is experimental |

## Results (from the README; not independently reproduced)

- 176 benchmarks; consistent 2-qubit (CX) gate reductions over Quartz, Qiskit, tket,
  Queso, GuoQ/Quarl. Quick demo: `rd32-v0_66.qasm` 16 → 7 CX (56%).
- Ablations: scheduled saturation and sequence reordering each contribute; larger rule
  sets trade convergence speed for final quality.

## Assumptions & limitations (theirs)

- IBM native gate set only (X, SX, RZ, CX). A new gate set ⇒ re-run rule inference.
- Optimization only — **no equivalence certificate** for the output.
- Two engines + ILP + a 9k rule file = heavy, gate-set-specific engineering.

## Open questions / things to verify before any comparison claim

- Does ZX absorption actually reach their CX counts, or does min-CX extraction need
  the ILP-style global reordering they add on top of saturation?
- T-count / non-Clifford optimization (phase folding, Reed-Muller) is the hard part —
  ZX spider fusion alone does not do it; we'd need the phase-polynomial machinery.
- Their 9,044 rules include Quartz-ported identities that may encode facts our ZX
  ruleset does not (e.g. SX Euler decompositions) — audit `rules.txt` before claiming
  coverage.

## File map (upstream)

- `seq-eg/rules.txt`, `rules_pairwise.txt`, `rules_full.txt` — the 65/3,067/9,044 rule
  sets (`gate_seq1 ==> gate_seq2`, `| ` bidirectional, `when qc != qt` guards).
- `seq-eg/rule_solver.py` — egglog saturation driver; `extractor.py` — extraction;
  `optimize.py` — ILP reordering; `compose_rules.py` — atomic→pairwise inflation.
- `dag-eg/` — the Rust/egg DAG optimizer.
- `benchmarks/` — 176 QASM circuits + baselines; `results_provided/` — precomputed data.
