---
type: paper
key: qian-2026-poseidon
title: "Poseidon: Profile-Guided Numerical Rewriting at Full-Application Scale"
authors: [Qian, Sathia, Ivanov, Hueckelheim, Hovland, Moses]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/1/Poseidon-Profile-Guided-Numerical-Rewriting-at-Full-Application-Scale"
slug: poseidon-numerical-rewriting
summary: >
  Poseidon is a modular framework that automates floating-point optimization for real applications inside
  a production compiler: it auto-extracts symbolic expressions from pre-optimized IR, derives numerical
  context from a small surrogate profile, and composes candidates from diverse techniques (Herbie's
  e-graph algebraic rewrites + ADAPT-style mixed-precision tuning) through a shared dynamic-programming
  solver. Reports e.g. a 1.46× speedup at 1e-7 relative error on a quaternion differentiator.
consult_for: >
  How e-graph algebraic rewriting (Herbie) is *composed* with a non-eqsat technique (precision tuning) via a
  shared solver at application scale — a systems-integration reference, tangential to e-hyp engine's core
  (FP accuracy is not our domain).
---

# Poseidon: Profile-Guided Numerical Rewriting at Full-Application Scale

**Cite as:** Qian et al. (2026), *Poseidon* · **EGRAPHS 2026** · **Source:** see `SOURCE.md`

> **Provenance caveat.** Entry from the EGRAPHS 2026 program abstract only — no attachment on the
> conference site and no arXiv preprint at time of writing. Tangential to e-hyp engine (kept for complete
> EGRAPHS 2026 coverage).

## Abstract (paraphrased, from the program page)

Choosing floating-point representations that balance performance and accuracy is hard, and applying
numerical optimizations (algebraic rewriting, mixed-precision tuning) to real code needs expertise and
application context. Poseidon automates this inside a production compiler: it extracts symbolic
expressions from pre-optimized IR, derives numerical context from a small surrogate profile, and
composes candidates from Herbie-style e-graph rewrites and ADAPT-style precision tuning via a shared
dynamic-programming solver. On a quaternion differentiator it reports a 1.46× speedup at relative
error 1e-7; the DOE LULESH proxy app is also mentioned (the program-page abstract is truncated).

## When to consult this paper (for e-hyp engine)

- Mostly a floating-point-optimization systems paper. The one transferable idea: e-graph algebraic
  rewriting (Herbie) is one candidate *generator* among several, unified by a **shared solver** at
  extraction/composition time — a pattern echoing the constraint-solver extraction papers
  ([yang-2026-asp-egg-extraction], [hong-2026-scheduling-modulo-equality]). Not core to our string-diagram
  engine.

## File map

- `source-url.txt` — the EGRAPHS 2026 details page (abstract source)
- `SOURCE.md` — provenance (abstract-only)
