---
type: paper
key: yin-2025-e-boost-extraction
title: "e-boost: Boosted E-Graph Extraction with Adaptive Heuristics and Exact Solving"
authors: [Yin, Song, Chen, Cai, Zhang, Yu]
year: 2025
venue: "arXiv 2508.13020"
arxiv: "2508.13020"
url: "https://arxiv.org/abs/2508.13020"
slug: e-boost-extraction
summary: >
  E-graph extraction is NP-hard. e-boost: parallelized heuristic
  extraction for multithreading + adaptive search-space pruning
  (parameterized cost threshold) + warm-start ILP. Targets logic
  synthesis / formal verification. Complements SmoothE (smooth) and
  optimism-eqsat (sound optimistic analysis).
consult_for: >
  docs/SEMANTICS.md §12 (extraction: ILP / heuristic / smooth / boosted —
  the extraction landscape in one place).
---

# e-boost: Boosted E-Graph Extraction

**arXiv:** 2508.13020 · **Authors:** Yin et al. · **Source:** see SOURCE.md

## TL;DR

Three-stage extraction for NP-hard e-graph optimisation:

1. **Parallel heuristic extraction** (multithreading).
2. **Adaptive pruning** via a parameterized cost threshold.
3. **Warm-start ILP** seeded by the heuristic.

## When to consult

- **Extraction landscape (docs/SEMANTICS.md §12).** Cite alongside
  `[cai-smoothe-asplos-2025]` (differentiable / smooth) and
  `[yin-2025-e-boost-extraction]` (this). Cost extraction $=$ greedy /
  heuristic / smooth / ILP / boosted; choose by problem scale.

## File map

- `alphaxiv.md`, `metadata.atom`, `arxiv-id.txt`
