# Source provenance

- **arXiv ID:** 2306.02521 (version v1, cs.LO, 5 Jun 2023; published at KR 2023)
- **Fetched:** 2026-06-04
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, ~41 KB, full paper page-by-page).
- **Exact-math layer:** ar5iv HTML (`ar5iv.html`, ~1.4 MB, 170 `<math>` nodes) **and**
  the arXiv LaTeX e-print (`src/`). The short formulas and rules quoted in NOTES.md
  were checked against the `.tex` source, not extracted markdown; longer
  definitions are paraphrased.
- **Diagram layer:** TikZ source present in `src/figures/figure_2.tex` (the
  chase/query homomorphism picture); described in prose in NOTES.md.
- **Equation fidelity:** **exact** for quoted formulas — checked against `src/*.tex`
  (`ers-chase.tex`, `sequents-ps.tex`, `simul.tex`, `figures/figure_1.tex`).
- **Notes:**
  - `arxiv.org/html/2306.02521` returned only the arXiv landing stub ("No HTML"),
    so it was discarded; ar5iv rendered correctly and is the HTML layer of record.
  - Title, authors, affiliations, year, and venue are taken from the LaTeX
    source (`src/main.tex` `\title`, `\author`) and agree with the arXiv Atom
    record (`metadata.atom`).
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `ar5iv.html` — ar5iv HTML (exact equations via MathML alttext)
  - `src/` — LaTeX source (entry point `main.tex`; body in `intro.tex`,
    `ers-chase.tex`, `sequents-ps.tex`, `simul.tex`, `conclusion.tex`,
    `notation.tex`, `appendix.tex`, `appendix-2.tex`; figures in `figures/`)
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
