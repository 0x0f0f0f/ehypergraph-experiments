# SOURCE — rewriting-coherence-hott

Provenance for `references/papers/rewriting-coherence-hott/`.

## Identity
- **Title:** A Rewriting Coherence Theorem with Applications in Homotopy Type Theory
- **Authors:** Nicolai Kraus, Jakob von Raumer (University of Nottingham)
- **arXiv:** 2107.01594 (v2, [cs.LO], 9 Nov 2022)
- **Published version:** Mathematical Structures in Computer Science (MSCS)
  32(7):982–1014, 2022. DOI 10.1017/S0960129523000026.
- **arXiv abs:** https://arxiv.org/abs/2107.01594
- Expands the authors' conference paper *Coherence via Wellfoundedness: Taming
  Set-Quotients in Homotopy Type Theory* (arXiv 2001.07655).
- **Agda formalization:** `bitbucket.org/fplab/confluencecoherence` (Agda 2.6.2.2);
  browsable HTML at `cs.nott.ac.uk/~psznk/agda/confluence/`.

## Sources used (fetched 2026-06-04)
- `arxiv-id.txt` — `2107.01594`.
- `alphaxiv.md` — full text from `https://www.alphaxiv.org/abs/2107.01594.md`
  (106 KB). **This is the primary NOTES base** — read in full. Header line
  `arXiv:2107.01594v2 [cs.LO] 9 Nov 2022` confirms the version/date.
- `paper.html` — rendered HTML from **ar5iv** (`ar5iv.labs.arxiv.org/html/2107.01594`;
  arXiv's own `arxiv.org/html` route was not used / not the saved copy). 2.4 MB,
  **1268 `<math>` MathML elements with `alttext=` LaTeX**, and the body runs all
  the way through §6 "Concluding remarks" and §5.4 "Pushouts of 1-types" — i.e.
  the full rendered article, not an abstract stub. This is the source for the
  **verbatim equations / theorem statements** copied into NOTES (the LaTeX inside
  `alttext`).
- `metadata.atom` — arXiv Atom API record.

## Equation / extraction fidelity
**Good for equations.** Formulas and theorem statements in NOTES.md are
copied from the ar5iv MathML `alttext` (LaTeX), e.g.
`\mathsf{isProp}(A)\vcentcolon\equiv\Pi(x\,y:A).x=y`,
`\Sigma=(\Sigma_{0},\Sigma_{1},\Sigma_{2})`, the Winkler–Buchberger / homotopy-
basis definitions, and Theorem 14. The alphaXiv markdown loses sub/superscripts
and the `↝`/`↭`/`⇔` rewriting arrows in places (it is a plain-text linearization),
so where it disagrees with the ar5iv `alttext`, trust `paper.html`'s alttext.
