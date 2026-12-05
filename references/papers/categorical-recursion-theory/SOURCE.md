# Source provenance — categorical-recursion-theory

Fetched 2026-06-04.

## What this paper is

Hofstra, P. & Scott, P. (2020). "Aspects of Categorical Recursion Theory."
arXiv:2001.05778 [math.CT], v1, 16 Jan 2020. A survey of category-theoretic
approaches to the theory of computation, written for the Jim Lambek memorial
volume.

## Sources used

1. **alphaXiv markdown** — `alphaxiv.md` (~128 KB, 3068 lines). The full body
   text; the primary base for NOTES.md.
   ```
   curl -L -sS --max-time 90 "https://www.alphaxiv.org/abs/2001.05778.md" \
     -o alphaxiv.md
   ```
   Sanity: >10 KB ✔. Read in full. alphaXiv inlines the displayed-math LaTeX as
   broken-across-lines plain text (e.g. the `τ_{X,Y}` diagram and the PCL axioms
   span several lines); equations were re-assembled by hand for NOTES.md.

2. **arXiv HTML** — `paper.html` (~2.3 MB, 5354 lines). Verified to be a real
   rendered body: `grep -c "<math"` → **657** MathML nodes (not a stub/404). Used
   to cross-check equation glyphs (the `s,k` combinator axioms, the
   universal-application square, the computable-map naming square).

3. **arXiv API metadata** — `metadata.atom` (1569 bytes). Confirms:
   title "Aspects of categorical recursion theory"; authors **Pieter Hofstra**,
   **Philip Scott**; published 2020-01-16T13:06:20Z; primary category math.CT.

## Equation / definition fidelity

- **High** for the definitions cited in NOTES.md. Def 5.5 (Turing category), the
  universal-application factoring `f = τ_{X,Y}∘(h×1)`, Thm 5.6 (recognition via
  self-application `•`), Def 5.8 (computable map naming square), Def 5.9 (PCA),
  Lemma 5.10 (fixed-point combinator `y a = a(y a)`, recursors), Def 5.12
  (simulation `b•ϕ(x)•ϕ(y)=ϕ(x•y)`), Thm 5.14 (PCA ⇔ Turing category), and the
  PCL axioms `kxy=x|y, sxyz=xz(yz), sxy↓` are transcribed from `alphaxiv.md`
  with line-wrap artefacts removed; cross-checked against `paper.html` MathML.
- Commutative diagrams in alphaXiv arrive as scattered arrow fragments
  (`OO✤`, `;;①`); their *content* (which square commutes) is preserved in prose.
- Section/Definition/Theorem numbers follow the paper's own numbering (Def 5.5,
  Thm 5.14, etc.).

## Files in this directory

- `arxiv-id.txt` — `2001.05778`.
- `alphaxiv.md` — full-text markdown (working source for NOTES.md).
- `paper.html` — arXiv HTML render (MathML equation cross-check).
- `metadata.atom` — arXiv API metadata.
- `SOURCE.md` — this file.
- `NOTES.md` — structured reading note.
