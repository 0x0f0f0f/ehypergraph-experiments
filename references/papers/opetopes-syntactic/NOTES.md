---
type: paper
key: curien-hothanh-mimram-2019-opetopes
title: "Syntactic approaches to opetopes"
authors: [Curien, Ho Thanh, Mimram]
year: 2019
venue: "arXiv 1903.05848"
arxiv: "1903.05848"
url: "https://arxiv.org/abs/1903.05848"
slug: opetopes-syntactic
summary: >
  Two *syntactic* presentations of opetopes — algebraic descriptions of
  higher-dim composition shapes — as sequent calculi. The first uses
  variables; the second uses higher addresses. Both are in bijection
  with traditional opetopes (Leinster free-operad, Kock et al. zoom
  complexes). Python implementation at github.com/altaris/opetopy.
consult_for: >
  Calculus alternatives (opetopic sequent calculus vs the enriched-equality
  deduction rules of `docs/SEMANTICS.md` §6), and an alternative to
  topological molecules for the composition shape (`docs/SEMANTICS.md` §8).
---

# Syntactic approaches to opetopes

**arXiv:** 1903.05848 · **Authors:** Curien, Ho Thanh, Mimram · **Source:** see SOURCE.md

## TL;DR

Opetopes — Baez-Dolan shapes for higher composition. Traditional
inductive defs (Leinster free-operad, Kock zoom complexes) are not
computer-friendly. This paper gives **two sequent calculi** in
bijection with opetopes. Implemented in Python (`opetopy` repo).

## When to consult

- **Calculus alternative.** Opetopic sequent calculus is the
  **algebraic / sequent** answer; our $\mathrm{Mol}(P)$ is the
  **topological / combinatorial** answer (`[hadzihasanovic-2024-book]`;
  `docs/SEMANTICS.md` §8).
- **Doctrine ladder.** Opetopic shapes are operadic — built bottom-up
  via grafting, with no global geometry. Tiers that need global geometry
  (braided / Frobenius; `docs/SEMANTICS.md` §4) are outside what grafting gives.

## Method (skeleton)

**Opetope-as-sequent.** An $n$-opetope $\omega$ derived from:

$$
\Gamma \vdash \omega : \mathrm{Opet}_n
$$

via rules:
- $(\mathrm{point})$: trivial 0-opetope.
- $(\mathrm{degen})$: $\mathrm{deg}(\omega) : \mathrm{Opet}_{n+1}$.
- $(\mathrm{shift})$: graft a fresh frame.
- $(\mathrm{paste})$: attach via an address.

**Higher addresses.** A path $a_1 \cdot a_2 \cdot \dots$ where each
$a_i$ is a face address of the previous opetope.

## Comparison with molecules

| ours (HK molecules)              | opetopic                                       |
| -------------------------------- | ---------------------------------------------- |
| $\ell$-cell                      | $\ell$-opetope                                 |
| $\partial^{-}, \partial^{+}$    | input frame, output frame                       |
| $\#_k$ pasting                   | grafting at an address                          |
| convex sub-molecule              | sub-opetope along an address                   |
| oriented thinness                | (intrinsic; no analogue needed)                |

The opetopic view treats "grafting" as bottom-up composition, the operadic
counterpart of pasting.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
