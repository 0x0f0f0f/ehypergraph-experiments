# Source provenance — universal-self-reference

- **arXiv id:** `math/0305282` (old-style identifier — used verbatim, with the
  `math/` prefix, in every URL below)
- **Title:** A Universal Approach to Self-Referential Paradoxes, Incompleteness
  and Fixed Points
- **Author:** Noson S. Yanofsky
- **Venue:** Bulletin of Symbolic Logic 9(3):362–386 (2003)
- **Fetched:** 2026-06-04
- **abs page:** https://arxiv.org/abs/math/0305282

## Readable layer
- `alphaxiv.md` — alphaXiv markdown
  (`https://www.alphaxiv.org/abs/math/0305282.md`), ~48 KB. **Caveat:** this is
  an OCR of the 2003 scanned/old-style PDF, so the plain text is heavily
  garbled (broken ligatures, e.g. "xed point" for "fixed point", "G•odel" for
  "Gödel", split words). Usable for prose/structure but not a reliable source
  for the formal statements.
- Because of the OCR garbling, the exact-math HTML (`paper.html`) is the
  authoritative readable layer for all formal content in NOTES.md.

## Exact-math layer
- `paper.html` — ar5iv / arXiv HTML for `math/0305282`, ~1.3 MB, with a real
  `<math>` MathML body (447 `<math>` elements). All theorem statements in
  NOTES.md are copied from this file's MathML `alttext` (LaTeX) attributes.
  Source resolved via `https://arxiv.org/html/math/0305282` /
  `https://ar5iv.labs.arxiv.org/html/math/0305282`.

## Metadata
- `metadata.atom` — arXiv Atom feed
  (`https://export.arxiv.org/api/query?id_list=math/0305282`); agrees with the
  bibliographic line above (paper banner `arXiv:math/0305282v1 [math.LO] 19 May
  2003` and the BSL citation).

## Equation fidelity
High for the statements quoted in NOTES.md — Theorems 1 (Cantor), 2
(generalized Cantor), 3 (Diagonal Theorem), 4 (Diagonalization Lemma) and 5
(Recursion Theorem) are taken from `paper.html` MathML `alttext`. The
displayed multi-line conclusion equations of Thm 1/2 (the "g not representable
by f" clause) are reconstructed from the in-order LaTeX fragments plus the body
prose ("not representable by f" appears 8× in the HTML). Diagrams are described
in prose.

## Files
```
arxiv-id.txt    "math/0305282"
alphaxiv.md     OCR'd readable layer (prose only — garbled, see caveat)
paper.html      ar5iv/arXiv HTML MathML (authoritative for formal statements)
metadata.atom   arXiv Atom feed
SOURCE.md       this file
NOTES.md        structured notes
```
