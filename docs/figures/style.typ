// Shared look for the README figures (Typst + CeTZ). Build with docs/figures/build.sh;
// one source renders a light and a dark SVG: `typst compile --input theme=dark …`.
#import "@preview/cetz:0.5.2"

#let dark = sys.inputs.at("theme", default: "light") == "dark"

#let pal = if dark {
  (
    fg: rgb("#e6edf3"), muted: rgb("#9198a1"), border: rgb("#3d444d"),
    surface: rgb("#151b23"), card: rgb("#0d1117"), accent: rgb("#4493f8"),
    z-fill: rgb("#2f6f3a"), z-stroke: rgb("#7ee787"),
    x-fill: rgb("#7d2a2a"), x-stroke: rgb("#ff9a9a"),
    h-fill: rgb("#6b5a12"), h-stroke: rgb("#f2cc60"),
    twist: rgb("#ffa657"), ok: rgb("#3fb950"), warn: rgb("#d29922"),
    hl: rgb("#1f3a5f"),
  )
} else {
  (
    fg: rgb("#1f2328"), muted: rgb("#59636e"), border: rgb("#d1d9e0"),
    surface: rgb("#f6f8fa"), card: rgb("#ffffff"), accent: rgb("#0969da"),
    z-fill: rgb("#c9efc4"), z-stroke: rgb("#2a7a32"),
    x-fill: rgb("#ffd2cf"), x-stroke: rgb("#b42318"),
    h-fill: rgb("#fff1a8"), h-stroke: rgb("#9a7b00"),
    twist: rgb("#c2410c"), ok: rgb("#1a7f37"), warn: rgb("#9a6700"),
    hl: rgb("#ddf4ff"),
  )
}

#let mono-font = "DejaVu Sans Mono"

// transparent page: the README swaps the light/dark SVG with <picture>
#let setup(doc) = {
  set page(width: auto, height: auto, margin: 12pt, fill: none)
  set text(font: "New Computer Modern", size: 10.5pt, fill: pal.fg)
  show math.equation: set text(font: "New Computer Modern Math")
  doc
}

#let mono(body) = text(font: mono-font, size: 0.86em, body)
#let small(body) = text(size: 0.82em, fill: pal.muted, body)

// ── string-diagram primitives (horizontal layout, left → right) ──────────────
#let wire-stroke = (paint: pal.fg, thickness: 0.9pt)

#let spider(pos, colour, label: none, name: none, r: 0.32) = {
  import cetz.draw: circle, content
  let (f, s) = if colour == "z" { (pal.z-fill, pal.z-stroke) } else { (pal.x-fill, pal.x-stroke) }
  circle(pos, radius: r, fill: f, stroke: (paint: s, thickness: 1pt), name: name)
  if label != none { content(pos, text(size: 0.9em, label)) }
}

#let hbox(pos, name: none, s: 0.26) = {
  import cetz.draw: rect, content
  let (x, y) = pos
  rect((x - s, y - s), (x + s, y + s), fill: pal.h-fill,
    stroke: (paint: pal.h-stroke, thickness: 1pt), name: name)
  content(pos, text(size: 0.8em, weight: "bold", [H]))
}

#let wire-label(pos, body, at: "north") = {
  import cetz.draw: content
  content(pos, text(size: 0.78em, fill: pal.muted, body), anchor: at, padding: 0.06)
}

// ── dataflow primitives: boxes with ports, constants, copy dots, curved wires ──
// a box of half-width w: inputs enter on the left at y ± d, the output leaves on the right
#let gate(pos, label, name: none, w: 0.36, fill: none, edge: none) = {
  import cetz.draw: rect, content
  let (x, y) = pos
  rect((x - w, y - w), (x + w, y + w), radius: 0.08, name: name,
    fill: if fill == none { pal.card } else { fill },
    stroke: if edge == none { (paint: pal.fg, thickness: 0.9pt) } else { edge })
  content(pos, text(size: 1.0em, label))
}
#let in-port(pos, i, n: 2, w: 0.36) = {
  let (x, y) = pos
  if n == 1 { (x - w, y) } else { (x - w, y + w * 0.5 - i * w) }
}
#let out-port(pos, w: 0.36) = (pos.at(0) + w, pos.at(1))

// a constant (a 0 → 1 box): a small pill with its value
#let const(pos, label, name: none) = {
  import cetz.draw: rect, content
  let (x, y) = pos
  rect((x - 0.2, y - 0.17), (x + 0.2, y + 0.17), radius: 0.17, name: name,
    fill: pal.surface, stroke: (paint: pal.muted, thickness: 0.8pt))
  content(pos, text(size: 0.78em, label))
}

// the copy (fan-out) of a value used twice
#let copy-dot(pos) = {
  import cetz.draw: circle
  circle(pos, radius: 0.07, fill: pal.fg, stroke: none)
}

// a wire from a to b with horizontal tangents at both ends
#let swire(a, b, stroke: none) = {
  import cetz.draw: bezier
  let (ax, ay) = a
  let (bx, by) = b
  let dx = (bx - ax) * 0.5
  bezier(a, b, (ax + dx, ay), (bx - dx, by), stroke: if stroke == none { wire-stroke } else { stroke })
}

#let badge(n) = box(fill: pal.accent, radius: 2pt, inset: (x: 3.5pt, y: 2pt), baseline: 20%,
  text(fill: pal.card, weight: "bold", size: 0.78em, n))

// rounded panel with a badge + title in the top-left corner
#let panel(a, b, label, n: none, name: none) = {
  import cetz.draw: rect, content
  rect(a, b, radius: 0.18, fill: pal.surface, stroke: (paint: pal.border, thickness: 0.8pt), name: name)
  let (x1, y1) = a
  let (x2, y2) = b
  content((calc.min(x1, x2) + 0.22, calc.max(y1, y2) - 0.2), anchor: "north-west",
    text(size: 0.92em, weight: "bold", fill: pal.fg)[#if n != none [#badge(n) ]#label])
}

// a store shard rendered as a table (header = shard key)
#let shard-table(key, rows, highlight: (), columns: ("gid", "src", "tgt", "val"), width: auto) = {
  let hdr = columns.map(c => text(fill: pal.muted, size: 0.8em, mono(c)))
  let cells = ()
  for (i, r) in rows.enumerate() {
    for v in r {
      cells.push(table.cell(fill: if i in highlight { pal.hl } else { none }, v))
    }
  }
  box(width: width, stroke: (paint: pal.border, thickness: 0.7pt), radius: 4pt, clip: true, fill: pal.card,
    table(
      columns: if width == auto { (auto,) * columns.len() } else { (1fr,) * (columns.len() - 1) + (1.7fr,) },
      stroke: (x, y) => if y > 1 { (top: 0.5pt + pal.border) } else { none },
      inset: (x: 5pt, y: 3.5pt), align: center + horizon,
      table.cell(colspan: columns.len(), fill: pal.surface, align: left, inset: (x: 6pt, y: 4pt),
        text(size: 0.82em, key)),
      ..hdr, ..cells,
    ),
  )
}
