---
type: paper
key: brown-2021-computational-category-theoretic-rewriting
title: "Computational Category-Theoretic Rewriting"
authors: [Brown, Patterson, Hanks, Fairbanks]
year: 2021
venue: "ICGT 2022"
arxiv: "2111.03784"
doi: "10.1007/978-3-031-09843-7_9"
url: "https://arxiv.org/abs/2111.03784"
slug: computational-category-theoretic-rewriting
summary: >
  Implements double-, single-, and sesqui-pushout rewriting generically in the category of
  (attributed) C-sets (the AlgebraicJulia/Catlab framework), deriving pushout-complement
  algorithms across slice categories, structured cospans and distributed graphs.
consult_for: >
  The ACSet/topos DPO model — an engineering reference for DPO in a presheaf topos. Consult for:
  generic DPO/SPO/SqPO over C-sets, the C-set-as-presheaf-topos framing, and how AlgebraicJulia
  does structured rewriting without saturation (no congruence closure / e-class merging).
---

# Computational Category-Theoretic Rewriting

*Brown, Patterson, Hanks, Fairbanks (2021)* — ICGT 2022.

## What it is
Shows how category theory gives executable specifications for **graph rewriting**, implementing **double-,
single-, and sesqui-pushout** rewriting generically in the category of **(attributed) C-sets** (Catlab /
AlgebraicJulia). Users inherit efficient **pushout-complement** algorithms across slice categories,
structured cospans, and distributed graphs by relating their (co)limits to the base category's.

## Relevance to e-hyp engine
AlgebraicJulia's ACSet framework is an engineering reference for generic DPO in a **presheaf topos**.
Key contrast: it does **generic structured DPO but no saturation** (no congruence closure / e-class
merging), whereas the e-hyp engine saturates with congruence closure but does not implement DPO.
Authors: Brown, Patterson, Hanks, Fairbanks (Topos Institute / U. Florida).
