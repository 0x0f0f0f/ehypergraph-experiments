// Two rewrites that match at once, rewriting in place vs saturation, and extraction.
// Engine run: rules strength, reassoc, div_self, mul_one on y1 = (a*2)/2, y2 = a*2 + b;
// matches per round = [2, 1, 1, 0].
#import "program.typ": *
#show: setup

#let chip(body, round: none, fresh: false) = box(
  inset: (x: 5pt, y: 3pt), radius: 3pt,
  fill: if fresh { pal.hl } else { pal.card },
  stroke: (paint: if fresh { pal.accent } else { pal.border }, thickness: 0.7pt),
  text(size: 0.9em)[#body#if round != none [ #text(size: 0.78em, fill: pal.accent, weight: "bold", round)]],
)
#let eclass(name, members) = box(width: 100%, inset: (x: 7pt, y: 5pt), radius: 5pt, fill: pal.card,
  stroke: (paint: pal.muted, thickness: 0.8pt, dash: (3pt, 2pt)),
  grid(columns: (2.0cm, 1fr), align: (left + horizon, left + horizon), column-gutter: 6pt,
    text(size: 0.85em, fill: pal.muted, name),
    members.join(h(4pt)),
  ))

#cetz.canvas(length: 1cm, {
  import cetz.draw: *
  let PW = 9.4
  let PH = 5.0

  // 1 · both rules match the shared a·2 at once
  panel((0, 0), (PW, PH), n: "1", [two rules match at the same time])
  group({ translate((0.55, 0.95)); prog-shared(redexes: true) })
  content((PW - 0.2, PH - 0.75), anchor: "north-east", box(width: 3.0cm, align(left, text(size: 0.82em)[
    #text(fill: pal.twist, weight: "bold")[strength] \ #text(size: 0.9em, mono("x·2 → x≪1")) \
    #v(2pt) #text(fill: pal.accent, weight: "bold")[reassoc] \ #text(size: 0.9em, mono("(x·y)/z → x·(y/z)"))
  ])))
  content((PW / 2, 0.42), small[the two redexes overlap on the shared #mono("a·2")])

  // 2 · rewriting in place commits to one of them
  panel((PW + 0.4, 0), (2 * PW + 0.4, PH), n: "2", [rewriting in place picks one])
  group({ translate((PW + 0.95, 0.95)); prog-shared(op: text(size: 0.9em, $<<$), k: [1]) })
  content((2 * PW + 0.15, PH - 0.75), anchor: "north-east", box(width: 3.0cm, align(left, text(size: 0.82em)[
    after #text(fill: pal.twist, weight: "bold")[strength]: \
    #mono("(a≪1)/2") matches \ no rule, so #mono("y₁") is stuck
  ])))
  content((PW + 0.4 + PW / 2, 0.42), small[the reassoc redex is gone; the order of rules decides the result])

  // 3 · saturation keeps both, as e-classes
  panel((0, -0.4), (PW, -0.4 - PH), n: "3", [saturation keeps both])
  content((PW / 2, -0.4 - PH / 2 - 0.05), box(width: 8.7cm, stack(spacing: 6pt,
    eclass([class of #mono("y₁")], (chip[#mono("(a·2)/2")], chip(round: "R1", fresh: true)[#mono("a·(2/2)")],
      chip(round: "R3", fresh: true)[#mono("a")])),
    eclass([class of #mono("a·2")], (chip[#mono("a·2")], chip(round: "R1", fresh: true)[#mono("a≪1")])),
    eclass([class of #mono("2/2")], (chip(round: "R1", fresh: true)[#mono("2/2")], chip(round: "R2", fresh: true)[#mono("1")])),
    text(size: 0.8em, fill: pal.muted)[
      #text(fill: pal.accent, weight: "bold")[R1] strength + reassoc fire together #h(6pt)
      #text(fill: pal.accent, weight: "bold")[R2] #mono("x/x → 1") \
      #text(fill: pal.accent, weight: "bold")[R3] #mono("x·1 → x") #h(6pt)
      #text(fill: pal.accent, weight: "bold")[R4] no new merges: fixpoint
    ],
  )))

  // 4 · extraction picks one member per class
  panel((PW + 0.4, -0.4), (2 * PW + 0.4, -0.4 - PH), n: "4", [extraction picks per class])
  group({ translate((PW + 0.95, -0.4 - PH + 0.95)); prog-reduced() })
  content((2 * PW + 0.15, -2.0), anchor: "north-east", box(width: 3.2cm, align(left, text(size: 0.85em)[
    #mono("y₁ = a") \ #mono("y₂ = (a≪1) + b") \ #small[taking #mono("≪") as cheaper than #mono("×")]
  ])))
  content((PW + 0.4 + PW / 2, -0.4 - PH + 0.42), small[every alternative stayed available, so no order of rules can lose this])
})
