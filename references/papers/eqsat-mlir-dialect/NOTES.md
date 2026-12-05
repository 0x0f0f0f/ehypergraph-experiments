---
type: paper
key: merckx-2025-eqsat-mlir-dialect
title: "eqsat: An Equality Saturation Dialect for Non-destructive Rewriting"
authors: [Merckx, Lopoukhine, Coward, Cheng, De Sutter, Grosser]
year: 2025
arxiv: "2505.09363"
url: "https://arxiv.org/abs/2505.09363"
slug: eqsat-mlir-dialect
summary: >
  An MLIR dialect ('eqsat') that represents e-graphs natively as MLIR IR, so equality
  saturation becomes a first-class compiler transformation orchestrated by existing MLIR
  passes, rather than an external egg/egglog library call.
consult_for: >
  Evidence that eqsat is being absorbed into compiler IRs (non-destructive rewriting as a
  native IR). Consult for: positioning the e-hyp engine against production eqsat tooling, and
  the 'eqsat as IR' framing relevant to exposing the columnar carrier as a compiler backend.
---

# eqsat: An Equality Saturation Dialect for Non-destructive Rewriting

*Merckx, Lopoukhine, Coward, Cheng, De Sutter, Grosser (2025)*.

## What it is
A new **MLIR dialect named `eqsat`** that represents e-graphs as MLIR code, making equality saturation a
**native, non-destructive rewriting** transformation inside the compiler — orchestrated by existing MLIR
passes — instead of round-tripping to an external egg/egglog library that emits a single optimized term.
Lets programmers apply eqsat to arbitrary domain-specific IRs through the standard compiler flow.

## Relevance to e-hyp engine
A datapoint for "eqsat as production infrastructure". Relevant to the open question of exposing the
columnar carrier as a compiler-grade IR. Authors: Merckx, Lopoukhine, Coward, Cheng, De Sutter, Grosser
(Ghent / Cambridge / Edinburgh).
