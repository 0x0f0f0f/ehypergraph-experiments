// The carrier on the running program: wire ids, shards, union-find classes, congruence.
// Real ids from one carrier holding the rules and y1 = (a*2)/2, y2 = a*2 + b (MONOIDAL enrichment).
#import "program.typ": *
#show: setup

#let gone(body) = text(fill: pal.muted, strike(body))

#cetz.canvas(length: 1cm, {
  import cetz.draw: *

  // ── panel 1: the program, with the wire ids lower() assigned ────────────────
  panel((0, 0), (9.4, 4.6), n: "1", [a program: two outputs, shared input])
  group({ translate((0.9, 0.55)); prog-lowered() })
  content((4.7, 0.3), small[numbers are wire ids; #mono("a·2") is written twice, with its own constants])

  // ── panel 2: the cell store ─────────────────────────────────────────────────
  panel((9.8, 0), (18.6, 4.6), n: "2", [the cell store: one table per shard])
  content((14.2, 2.3), text(size: 0.92em, std.grid(columns: 2, column-gutter: 10pt, align: top,
    shard-table(
      [#mono("grade 1 · 2→1 · ×")],
      (
        (mono("c13"), mono("18\u{a0}19"), mono("20"), []),
        (gone(mono("c17")), gone(mono("18\u{a0}24")), gone(mono("25")), text(size: 0.8em, fill: pal.muted)[retired]),
        (mono("c22"), mono("18\u{a0}29"), mono("30"), text(size: 0.8em, fill: pal.accent, weight: "bold")[R1]),
      ),
      highlight: (2,),
      columns: ("gid", "src", "tgt", ""),
    ),
    shard-table(
      [#mono("grade 2 · rules")],
      (
        (mono("r0"), mono("2"), mono("4"), text(size: 0.8em)[strength]),
        (mono("r1"), mono("9"), mono("11"), text(size: 0.8em)[reassoc]),
        (mono("r2"), mono("13"), mono("14"), text(size: 0.8em)[div_self]),
        (mono("r3"), mono("17"), mono("15"), text(size: 0.8em)[mul_one]),
      ),
      columns: ("gid", "lhs", "rhs", ""),
    ),
  )))
  content((14.2, 0.3), box(width: 8.4cm, align(center, small[
    rule patterns are cells too (the 4 other #mono("×") rows); a rule is a grade-2 row, the theory a grade-3 row
  ])))

  // ── panel 3: the enriched union-find ────────────────────────────────────────
  panel((0, -0.4), (9.4, -5.6), n: "3", [the enriched union-find over wire ids])
  let node(p, id, root: false) = {
    circle(p, radius: 0.27, name: "w" + id,
      fill: if root { pal.hl } else { pal.card },
      stroke: (paint: if root { pal.accent } else { pal.border }, thickness: if root { 1.2pt } else { 0.8pt }))
    content(p, mono(id))
  }
  let edge(a, b, s: 0, fresh: none) = {
    let col = if s == 1 { pal.twist } else if fresh != none { pal.ok } else { pal.muted }
    line("w" + a, "w" + b, mark: (end: ">", fill: col, scale: 0.7),
      stroke: (paint: col, thickness: 1pt, dash: if fresh != none { "dashed" } else { none }))
    if fresh != none {
      content(("w" + a, 50%, "w" + b), text(size: 0.7em, fill: pal.ok, weight: "bold", fresh),
        anchor: "east", padding: 0.08)
    }
  }
  let yr0 = -1.75
  let yc = -3.0
  let cl(x, body) = content((x, yc - 0.45), anchor: "north", text(size: 0.75em, fill: pal.muted, body))
  node((1.3, yr0), "22", root: true)
  node((0.65, yc), "18")
  node((1.95, yc), "30")
  edge("18", "22", fresh: "R3")
  edge("30", "22", fresh: "R1")
  cl(1.3, [#mono("y₁") ≡ #mono("a")])
  node((3.9, yr0), "20", root: true)
  node((3.25, yc), "25")
  node((4.55, yc), "28")
  edge("25", "20")
  edge("28", "20", fresh: "R1")
  cl(3.9, [#mono("a·2") ≡ #mono("a≪1")])
  node((6.5, yr0), "1", root: true)
  node((5.85, yc), "19")
  node((6.5, yc), "21")
  node((7.15, yc), "24")
  for w in ("19", "21", "24") { edge(w, "1") }
  cl(6.5, [every constant #mono("2")])
  // inset: the same pointers carry a group label
  line((8.05, -1.4), (8.05, -3.9), stroke: (paint: pal.border, thickness: 0.6pt))
  node((8.75, yr0), "q", root: true)
  node((8.75, yc), "p")
  edge("p", "q", s: 1)
  content(("wp", 50%, "wq"), text(size: 0.7em, fill: pal.twist, $sigma$ + [=1]), anchor: "east", padding: 0.06)
  content((8.75, yc - 0.45), anchor: "north", text(size: 0.75em, fill: pal.twist)[ZX: #mono("H")])
  content((4.7, -4.85), box(width: 8.9cm, align(center, small[
    arrows go child #sym.arrow parent; dashed: merges made by rules, with their round.
    Every arrow carries a label $sigma$ (here all $0$); under the ZX enrichment $sigma = 1$ is a Hadamard,
    an edge rather than a cell.
  ])))

  // ── panel 4: congruence = common-subexpression elimination ──────────────────
  panel((9.8, -0.4), (18.6, -5.6), n: "4", [congruence shares the duplicate])
  content((14.2, -2.75), align(center, stack(spacing: 8pt,
    $"sig"(c) = (f, m, "canon"(partial^- c), v(c))$,
    text(size: 0.92em)[the three constant-#mono("2") cells agree: #mono("19") ≡ #mono("21") ≡ #mono("24") ≡ #mono("1")],
    text(size: 0.92em)[#mono("sig(c13)") $=$ #mono("sig(c17)") $= (times, 1, [18, 1], -)$],
    text(size: 0.92em)[$arrow.r.double$ merge #mono("25") ≡ #mono("20"), retire #mono("c17")],
  )))
  content((14.2, -4.85), align(center, small[rebuild does this before any rule fires: \ the second #mono("a·2") becomes the first, so #mono("y₁") and #mono("y₂") share it]))
})
