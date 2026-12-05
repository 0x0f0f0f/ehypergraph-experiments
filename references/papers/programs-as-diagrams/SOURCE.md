# Source provenance — programs-as-diagrams

- **arXiv id+version:** 2208.03817v4 [cs.LO] (28 Mar 2023)
- **Fetched:** 2026-06-04
- **Readable layer:** alphaXiv markdown (`alphaxiv.md`, ~263 KB / 12 440 lines —
  this is a **book-length monograph**, 8 chapters + preface + bibliography +
  index). Read structurally end to end (front matter, Ch 2 monoidal computers,
  Ch 3 fixpoints / Fundamental Theorem, Ch 8 program-closed categories; Chs 4–7
  skimmed). This is the base for NOTES.md.
- **Exact-math layer: none.** Both arXiv HTML and ar5iv failed:
  - `https://arxiv.org/html/2208.03817` → 10 KB stub containing "HTML is not
    available" / "No HTML for this paper" (arXiv has no rendered HTML for this
    book-length submission).
  - `https://ar5iv.labs.arxiv.org/html/2208.03817` → 16 KB stub, no `<math>`
    nodes, body contains "Conversion ... ERROR".
  Both stubs were **deleted**. So there is **no MathML alttext source** for this
  paper — exact equations are **alphaXiv-only (lossy)**.
- **Metadata:** `metadata.atom` — arXiv Atom API record. Title/author/year/version also appear in the alphaXiv header
  (`arXiv:2208.03817v4 [cs.LO] 28 Mar 2023`, "Programs as Diagrams: From
  Categorical Computability to Computable Categories", Dusko Pavlovic). Published
  as a Springer book (2023, *Theoretical Computer Science and General Issues* /
  monograph) — confirm exact series/DOI before citing in print.

## Equation-fidelity implication

**Equation fidelity is lossy (alphaXiv-only).** alphaXiv linearizes the LaTeX:
display equations are broken across many short lines, subscripts/superscripts are
flattened, and the heavy string-diagram **figures (the actual pictures) are lost
entirely** — they appear as scattered single-letter tokens (`{}`, `[]`, `•`, box
labels). NOTES.md therefore reconstructs equations in readable ASCII and is
**explicit that they are reconstructed, not verbatim MathML**. For any equation
or diagram that must be exact, consult the **PDF** (the arXiv PDF or the Springer
book) — do not trust a transcribed subscript from this layer.

## Files

- `arxiv-id.txt` — `2208.03817`
- `alphaxiv.md`  — full readable text (alphaXiv), NOTES base
- `SOURCE.md`    — this file
- `NOTES.md`     — the structured notes artifact

(No `paper.html`: neither HTML renderer produced a real body.)
