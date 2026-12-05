# Source provenance

- **arXiv ID:** 1512.06751 (version v3, 4 May 2017 — the JFP "Theoretical Pearls" final)
- **Fetched:** 2026-06-25
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** ar5iv HTML MathML (`paper.html`) — LaTeXML render, 205 `<math>` nodes, original LaTeX in each `alttext`. (arXiv's own `/html/` returned the "No HTML for this paper" stub, as expected for a 2015 submission; ar5iv rendered fully.)
- **Diagram layer:** TikZ source in `src/trivalinlam-jfp-final.tex` — all string diagrams (`@`/`λ` nodes, η/β rewrites, type-annotated wires, 3-coloring vertices) and the trivalent-map decomposition pictures are TikZ; the planar/toric `K4` and Petersen embeddings are also TikZ. This is the authority for every diagram in the paper.
- **Equation fidelity:** exact (MathML `alttext` + `.tex`).
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — ar5iv HTML (exact equations via MathML `alttext`)
  - `src/trivalinlam-jfp-final.tex` — LaTeX source (TikZ diagram code + math backstop); entry point, `\begin{document}` lives here
  - `src/jfp1-tweaked.cls` — the JFP document class (needed only to recompile)
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching

## Notes

- Published version: *Journal of Functional Programming* 26, e21 (2016), doi:10.1017/S095679681600023X. The arXiv v3 is the camera-ready ("ZU064-05-FPR trivalinlam-jfp-final").
- The TikZ uses a local `->-` decorations.markings style for oriented wires and the `xy` package (`\xymatrix`) for the two 2-cell pasting diagrams of the reflexive-object adjunction; those two are `xy`, not TikZ.
