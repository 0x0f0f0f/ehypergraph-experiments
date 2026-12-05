# Source provenance

- **arXiv ID:** 1308.5409 (version v1, the only version)
- **Title:** "Second-Order Algebraic Theories (Extended Abstract)"
- **Authors:** Marcelo Fiore, Ola Mahmoud (University of Cambridge, Computer Laboratory)
- **Venue:** MFCS 2010 (Mathematical Foundations of Computer Science), LNCS 6281,
  pp. 368–380. The arXiv v1 was posted 2013-08-25 but the paper itself is the
  MFCS 2010 extended abstract.
- **Fetched:** 2026-06-04
- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — the NOTES.md base. Clean
  page-by-page extraction; displayed math is mangled (Yoneda arrows render as `/ /`,
  subscripts split across lines) so it is not authoritative for equations.
- **Exact-math layer:** ar5iv HTML (`paper.html`, 1.6 MB, 268 `<math>` nodes) —
  exact equations via MathML `alttext` — PLUS the LaTeX e-print (`src/FioreMFCS2010.tex`)
  as the authoritative backstop. arXiv's own `/html/1308.5409` returned
  "No HTML for '1308.5409'" (LaTeXML never produced it), so ar5iv is the HTML render.
- **Diagram layer:** LaTeX source in `src/FioreMFCS2010.tex` — the paper uses
  `xymatrix`/`tikz`-style commuting diagrams (substitution-monoid square, clone
  naturality square); the key definitions are transcribed into NOTES.md from
  the `.tex`.
- **Equation fidelity:** exact — all cited definitions/equations transcribed from
  `src/FioreMFCS2010.tex` (single self-contained file) and cross-checked against the
  ar5iv MathML. Do not trust `alphaxiv.md` for displayed math.
- **Metadata:** title, authors, date confirmed from the arXiv abstract page (`arxiv.org/abs/1308.5409`),
  the paper's own header lines, and the arXiv Atom record (`metadata.atom`).
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — ar5iv HTML render (exact equations via MathML alttext)
  - `src/FioreMFCS2010.tex` — LaTeX source (authoritative math + diagram code, entry point; single file)
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
