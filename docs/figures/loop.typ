#import "style.typ": *
#show: setup

#let W = 3.55
#let Hh = 1.15

#let station(pos, n, head, body, name, outline: none) = {
  import cetz.draw: rect, content
  let (x, y) = pos
  rect((x - W / 2, y - Hh), (x + W / 2, y + Hh), radius: 0.16, name: name,
    fill: pal.card, stroke: if outline == none { (paint: pal.accent, thickness: 1pt) } else { outline })
  content((x - W / 2 + 0.15, y + Hh - 0.14), anchor: "north-west", box(width: (W - 0.3) * 1cm,
    par(leading: 0.45em, text(size: 0.95em)[#if n != none [#badge(n) ]#strong(head) \ #small(body)])))
}

#cetz.canvas(length: 1cm, {
  import cetz.draw: *
  let st = (paint: pal.fg, thickness: 1pt)
  let mk = (end: ">", fill: pal.fg, scale: 0.8)

  station((0, 0), none, [lower], [diagrams and rules become cells of one store; the theory is a grade-3 cell], "in",
    outline: (paint: pal.border, thickness: 0.8pt))
  station((4.1, 0), "1", [canonize], [absorb the laws the doctrine supplies: spider fusion, snake yank], "can")
  station((8.2, 0), "2", [rebuild], [congruence: cells with equal signatures get their outputs merged], "reb")
  // decision diamond
  let (dx, dy) = (11.6, 0)
  line((dx, dy + 0.75), (dx + 0.75, dy), (dx, dy - 0.75), (dx - 0.75, dy), close: true, name: "stop",
    fill: pal.surface, stroke: (paint: pal.fg, thickness: 0.9pt))
  content((dx, dy), text(size: 0.8em, weight: "bold")[done?])
  station((15.0, 0), "3", [read], [one matcher per theory joins shards on #mono("canon") roots, under $sigma$ and convexity guards], "read")
  station((19.1, 0), "4", [write], [find-or-create the RHS cells, #mono("assert_eq") the roots, log a proof edge], "wr")

  line("in.east", "can.west", stroke: st, mark: mk)
  line("can.east", "reb.west", stroke: st, mark: mk)
  line("reb.east", (dx - 0.75, dy), stroke: st, mark: mk)
  line((dx + 0.75, dy), "read.west", stroke: st, mark: mk)
  content(((dx + 0.75 + 15.0 - W / 2) / 2, 0.22), small[no])
  line("read.east", "wr.west", stroke: st, mark: mk)
  // next round: back from write to canonize, underneath
  line("wr.south", (19.1, -1.75), (4.1, -1.75), "can.south", stroke: st, mark: mk)
  content((15.0, -1.98), small[next round · the rule #mono("mask") (an #mono("int64")) picks which rules fire])

  // outputs
  line((dx, dy + 0.75), (dx, 2.3), stroke: st, mark: mk)
  content((dx + 0.15, 1.45), anchor: "west", small[yes: goal, fixpoint or fuel])
  let outs = (
    ([#mono("equiv(a, b)")], [label-aware equality]),
    ([#mono("explain(a, b)")], [proof certificate, re-checked without the store]),
    ([#mono("extract")], [cheapest representative as a discopy diagram]),
  )
  content((dx, 2.95), std.grid(columns: 3, column-gutter: 8pt,
    ..outs.map(((h, b)) => box(width: 4.0cm, inset: 6pt, radius: 4pt, fill: pal.surface,
      stroke: (paint: pal.border, thickness: 0.7pt),
      par(leading: 0.45em, text(size: 0.92em)[#strong(h) \ #small(b)])))))
})
