---
type: paper
key: defelice-2020-discopy
title: "DisCoPy: Monoidal Categories in Python"
authors: [de Felice, Toumi, Coecke]
year: 2020
venue: "ACT 2020, EPTCS 333, pp. 183–197"
arxiv: "2005.02975"
doi: "10.4204/EPTCS.333.13"
url: "https://arxiv.org/abs/2005.02975"
slug: discopy-act-2020
summary: >
  The canonical DisCoPy paper: an open-source Python toolbox for computing with
  monoidal categories.  Diagrams = Pythonic data structures (Type, Box, Diagram)
  with composition >>, tensor @, identity id; Functor sends them anywhere
  (matrices, quantum circuits, neural nets, lambeq pregroup grammar).
  Built on free monoidal/rigid/closed/Frobenius categories with a faithful
  representation theorem.  Originally implemented for DisCoCat (Coecke--Sadrzadeh--Clark);
  since used for ZX, signal-flow, quantum NLP, and category-theoretic ML.
consult_for: >
  The canonical reference for the DisCoPy bridge functors; the public
  >>/@/id/dom/cod contract our carrier duck-types; the Diagram.inside layer
  decomposition (foliation).
---

# DisCoPy: Monoidal Categories in Python

**Cite as:** de Felice, Toumi & Coecke (2020), *DisCoPy: Monoidal Categories in
Python*, EPTCS 333 (ACT 2020) `[defelice-2020-discopy]` · arXiv:2005.02975 ·
doi:10.4204/EPTCS.333.13.

## TL;DR

DisCoPy is *the* Python toolkit for category-theoretic computing with string
diagrams.  Free monoidal category presented as a hierarchy of Python classes
(`Ty`, `Box`, `Diagram`); composition is `>>`, tensor is `@`; arbitrary
functors interpret diagrams in any target category (`MatrixFunctor`,
`TensorFunctor`, `QuantumFunctor`, ...).  Rigid/closed/Frobenius extensions
included.  Builds on Selinger's survey; downstream consumers: lambeq (Coecke
QNLP), pyzx, optics, Categorical Deep Learning.

## When to consult

- Our carrier duck-types the DisCoPy category interface (`ARCHITECTURE.md` §1).
  Spec here is authoritative for `dom`/`cod`/`>>`/`@`/`id`.
- The Diagram foliation (`Diagram.inside : tuple[Layer]`): a layer-by-layer
  decomposition of a diagram, useful when exporting a diagram step by step.
- Higher-order DisCoCat `[toumi-2024-higher-order-discocat]` extends the
  framework upward to the CCC and Peirce's existential graphs; see
  `[toumi-2022-discopy-quantum-cs]` for the later DisCoPy rewrite.

## Key contributions

- A faithful Python implementation of free monoidal categories (Mac Lane
  coherence respected).
- Rigid, autonomous, closed, Frobenius, hypergraph extensions.
- A generic `Functor` class — any subclass that implements `__call__` on
  generators yields a monoidal functor on diagrams.
- DisCoCat reduction: parse a sentence in a pregroup grammar, interpret it
  as a quantum circuit via the DisCoCat functor.

## References

- Selinger 2011, *Survey of graphical languages*
  `[selinger-2011-string-diagrams-survey]`.
- Bonchi, Sobociński, Zanasi.  String-diagram rewriting line.
- Coecke, Sadrzadeh, Clark.  Original DisCoCat.

## File map

- `alphaxiv.md` — full readable text.
- `paper.html` — arXiv-HTML (MathML alttext for exact equations).
- `arxiv-id.txt` — `2005.02975`.
