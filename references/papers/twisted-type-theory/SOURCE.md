# Source provenance — twisted-type-theory

- **arXiv id:** 2602.17480 (v1, submitted 19 Feb 2026; cs.LO / math.CT)
- **Fetched:** 2026-06-05
- **Readable layer:** alphaXiv markdown (`alphaxiv.md`, ~75 KB) — full text, read
  in full. Base for NOTES.md. (OCR-flattened: stacked Σ/Π/Hom indices land on
  separate lines, `Ż`/`§`/`▷` stand in for the context-extension glyphs, `op`
  superscripts drop to baseline.)
- **Exact-math layer:** arXiv-HTML (`paper.html`, ~2.1 MB, 393 `<math>` blocks,
  full body, no "No HTML" stub). LaTeXML MathML carries the original LaTeX in each
  node's `alttext` — the authoritative source for any equation/rule transcribed
  verbatim. Title in `<title>` confirms "Directed type theory, with a twist".
- **Diagram layer + math backstop:** LaTeX e-print `src/` (entry point
  `main.tex`, with `newmacros.sty`, `preamble.sty`, `quiver.sty`,
  `references.bib`). Diagram-heavy (uses `quiver.sty` / `tikz-cd`-style commutative
  squares for fibrations, the arrow category `A^→`, straightening squares). The
  ground truth for those diagrams.
- **Metadata page:** `abs.html` (arXiv /abs page). Title/authors/date were taken
  from the citation_* meta tags on the /abs page (see confirmation below). No
  `metadata.atom` written.
- **Equation fidelity:** exact available (MathML `alttext` in `paper.html` + the
  `.tex` source). Rule statements quoted in NOTES.md are transcribed from the
  alphaXiv readable layer and cross-checked against these; treat the displayed
  ASCII-ified forms (e.g. `Hom_A(a,b)`) as faithful-in-content renderings of the
  typeset rules, and re-pull from `paper.html`/`src/main.tex` if a literal glyph
  matters.

## Title / authors / year confirmation (from arXiv /abs citation_* meta + paper header)

- **Title:** "Directed type theory, with a twist" (verbatim — `<title>` of
  `paper.html`, `citation_title` of `abs.html`, and `\title{}` in `src/main.tex`).
- **Authors:** **Fernando Chu** and **Paige Randall North** (both Utrecht
  University, Netherlands), as in the paper byline.
- **Year:** 2026 (submitted 19 Feb 2026 — `citation_date` 2026/02/19; the source
  tarball was last modified 2026-02-19/20).
- **Venue:** preprint typeset in the LIPIcs class (`lipics-v2021.cls`); the
  `\EventLongTitle` is still the template placeholder ("42nd Conference on Very
  Important Topics (CVIT 2016)"), so no specific conference is claimed here — record
  it as a LIPIcs-formatted arXiv preprint.

## Files

- `arxiv-id.txt` — `2602.17480`
- `alphaxiv.md` — full readable text (alphaXiv) — NOTES base
- `paper.html` — arXiv-HTML (exact equations/rules via MathML `alttext`)
- `abs.html` — arXiv /abs page (citation_* metadata fallback)
- `src/` — LaTeX e-print: `main.tex` (entry), `newmacros.sty`, `preamble.sty`,
  `quiver.sty` (commutative-diagram code), `references.bib`
- `SOURCE.md` — this file
- `NOTES.md` — structured notes
