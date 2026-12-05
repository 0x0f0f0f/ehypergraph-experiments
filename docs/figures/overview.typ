#import "program.typ": *
#show: setup

#cetz.canvas(length: 1cm, {
  import cetz.draw: *
  let st = (paint: pal.fg, thickness: 1pt)
  let mk = (end: ">", fill: pal.fg, scale: 0.75)
  let H = 5.2

  // ── 1. diagrams ─────────────────────────────────────────────────────────────
  panel((0, 0), (5.6, H), n: "1", [string diagrams])
  group({ translate((0.45, 1.05)); scale(0.86); prog-lowered(ids: false) })
  content((2.8, 0.55), box(width: 5cm, align(center, small[programs, circuits, ZX; terms are the one-output case])))

  // ── 2. carrier ──────────────────────────────────────────────────────────────
  panel((6.4, 0), (12.6, H), n: "2", [one store, one union-find])
  content((9.5, 3.15), text(size: 0.92em, shard-table(
    [#mono("grade 1 · 2→1 · ×")],
    (
      (mono("c13"), mono("18\u{a0}19"), mono("20")),
      (mono("c17"), mono("18\u{a0}24"), mono("25")),
      (mono("c22"), mono("18\u{a0}29"), mono("30")),
    ),
    columns: ("gid", "src", "tgt"),
  )))
  // mini union-find: the class of a·2
  let n(p, id, root: false) = {
    circle(p, radius: 0.24, name: "u" + id, fill: if root { pal.hl } else { pal.card },
      stroke: (paint: if root { pal.accent } else { pal.border }, thickness: 1pt))
    content(p, text(size: 0.8em, mono(id)))
  }
  n((8.0, 1.6), "20", root: true)
  n((7.35, 0.75), "25")
  n((8.65, 0.75), "28")
  line("u25", "u20", stroke: (paint: pal.muted, thickness: 1pt), mark: (end: ">", fill: pal.muted, scale: 0.55))
  line("u28", "u20", stroke: (paint: pal.muted, thickness: 1pt), mark: (end: ">", fill: pal.muted, scale: 0.55))
  content((10.75, 1.2), box(width: 3.1cm, small[wires merge into classes; edges carry $sigma$ (a Hadamard is $sigma = 1$)]))

  // ── 3. the loop ─────────────────────────────────────────────────────────────
  panel((13.4, 0), (20.2, H), n: "3", [saturate])
  let (cx, cy) = (16.8, 2.6)
  let pos = ((cx, cy + 1.3), (cx + 2.0, cy), (cx, cy - 1.3), (cx - 2.0, cy))
  let labs = ([canonize], [rebuild], [read], [write])
  for (i, p) in pos.enumerate() {
    content(p, box(fill: pal.card, stroke: (paint: pal.accent, thickness: 1pt), radius: 3pt,
      inset: (x: 5pt, y: 3pt), text(size: 0.85em)[#badge(str(i + 1)) #labs.at(i)]), name: "s" + str(i))
  }
  let am = (end: ">", fill: pal.fg, scale: 0.6)
  bezier("s0.east", "s1.north", (cx + 1.95, cy + 1.3), stroke: st, mark: am)
  bezier("s1.south", "s2.east", (cx + 1.95, cy - 1.3), stroke: st, mark: am)
  bezier("s2.west", "s3.south", (cx - 1.95, cy - 1.3), stroke: st, mark: am)
  bezier("s3.north", "s0.west", (cx - 1.95, cy + 1.3), stroke: st, mark: am)
  content((cx, cy), align(center, small[until goal, \ fixpoint or fuel]))
  content((cx, 0.45), small[#mono("equiv") · #mono("explain") · #mono("extract")])

  line((5.65, 2.6), (6.35, 2.6), stroke: st, mark: mk)
  content((6.0, 2.85), text(size: 0.75em, fill: pal.muted)[lower])
  line((12.65, 2.6), (13.35, 2.6), stroke: st, mark: mk)
})
