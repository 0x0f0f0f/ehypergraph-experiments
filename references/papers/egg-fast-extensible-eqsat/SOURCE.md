# Source provenance

- **arXiv ID:** 2004.03082 (v3, 2020-11-07; the POPL 2021 camera-ready)
- **Fetched:** 2026-06-08
- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — 2126 lines, used as base for prose.
- **Exact-math layer:** **LaTeX e-print source (`src/`)** — primary authority for definitions, theorem statements, and pseudocode. ar5iv HTML (`paper.html`, 1.3MB) kept as secondary copy with MathML `alttext`.
- **Diagram layer:** No TikZ in this paper. All figures are external (PDF/PNG); the LaTeX only `\includegraphics` them. The four-panel e-graph rewrite sequence is `overview1.pdf … overview4.pdf` under `src/fig/` (not extracted — they live in the original tarball; the `.drawio` sources sat alongside but were stripped as binary noise).
- **Equation fidelity:** exact (definitions transcribed from `src/02-background.tex`, `src/03-rebuilding.tex`, `src/04-tricks.tex`; pseudocode paraphrased).
- **Why the LaTeX is the authority for this one:** LaTeX chosen as authority: prose, definitions and proofs all live in the `.tex`. The alphaXiv extraction is faithful but the LaTeX is the canonical text.

## Files

- `arxiv-id.txt` — `2004.03082`, for re-fetching.
- `metadata.atom` — arXiv API metadata (DOI `10.1145/3434304`, POPL 2021, 25 pages).
- `alphaxiv.md` — full text in markdown (readable base; 2126 lines).
- `paper.html` — ar5iv-rendered HTML with MathML `alttext` (secondary math source; 1.3MB).
- `src/` — LaTeX e-print source. Entry point `egg.tex`. Structure:
  - `00-abstract.tex`, `01-intro.tex`, `02-background.tex` (e-graph definitions, congruence inv., hashcons inv.)
  - `03-rebuilding.tex` (the rebuilding algorithm, proof, evaluation)
  - `04-tricks.tex` (e-class analyses, conditional/dynamic rewrites, extraction)
  - `05-impl.tex` (egg implementation, Runner/Extractor)
  - `06-case-studies.tex` (Herbie, Spores, Szalinski)
  - `09-related.tex`, `10-conclusion.tex`
  - `91-lambda-rules.tex`, `92-lambda-code.tex` (lambda partial-evaluator example)
  - `macros.tex`, `results.tex` (metric placeholders), `references.bib`, `egg.bbl`
  - `fig/` — external figures (PDF + PNG + drawio sources)
- `SOURCE.md` — this file.

## Notes

- arXiv-HTML (`arxiv.org/html/2004.03082`) returns "No HTML for this paper" — ar5iv is the working render.
- The PDF figures in `src/fig/` were kept; the `_build/` artifact directory was deleted before commit. The `.drawio` files are diagram sources for the e-graph rewrite figures and `overview1..4.pdf`.
