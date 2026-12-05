// Quantum teleportation ≟ identity, and the engine's replay chain for a = b = 1.
// Engine: tests._harness.prove(teleport(a, b), Id(1), zx.explicit_axioms, doctrine=ZX_ABSORBED)
// proves all four outcomes in 1 round (1 rule match for a = 0, 2 for a = 1);
// forward_replay labels: color_change → spider fusion → snake yank → spider fusion (×2 when a = 1).
#import "style.typ": *
#show: setup

#let ws = wire-stroke
#let ph(body) = text(size: 0.62em, body)
#let note(pos, body, at: "south") = {
  import cetz.draw: content
  content(pos, text(size: 0.72em, fill: pal.muted, body), anchor: at, padding: 0.05)
}
#let classical(a, b) = {
  import cetz.draw: *
  bezier(a, b, (a.at(0) + 0.6, a.at(1) - 0.6), (b.at(0) - 0.6, b.at(1) + 0.9),
    stroke: (paint: pal.muted, thickness: 0.7pt, dash: (1.5pt, 1.8pt)),
    mark: (end: ">", fill: pal.muted, scale: 0.5))
}

#let W = 19.2
#let SW = (W - 3 * 0.4) / 4
#let SH = 3.5
#let TH = 4.6

#cetz.canvas(length: 1cm, {
  import cetz.draw: *

  // a · the protocol
  panel((0, 0), (W, TH), n: "a", [quantum teleportation, as a string diagram])
  group({
    translate((0.6, 0.35))
    let (yt, ym, yb) = (2.95, 1.85, 0.75)
    content((0, yt), $psi$, anchor: "east", padding: 0.1)
    line((0, yt), (3.9, yt), stroke: ws)
    swire((1.25, (ym + yb) / 2), (1.9, ym))
    swire((1.25, (ym + yb) / 2), (1.9, yb))
    line((1.9, ym), (4.75, ym), stroke: ws)
    line((1.9, yb), (8.1, yb), stroke: ws)
    line((2.65, ym), (2.65, yt), stroke: ws)
    spider((1.25, (ym + yb) / 2), "z", r: 0.24)
    spider((2.65, ym), "z", r: 0.24)
    spider((2.65, yt), "x", r: 0.24)
    spider((3.9, yt), "x", label: ph($a pi$), r: 0.27)
    hbox((3.75, ym), s: 0.21)
    spider((4.75, ym), "x", label: ph($b pi$), r: 0.27)
    spider((6.0, yb), "z", label: ph($b pi$), r: 0.27)
    spider((7.2, yb), "x", label: ph($a pi$), r: 0.27)
    content((8.1, yb), $psi$, anchor: "west", padding: 0.1)
    classical((4.0, yt - 0.3), (7.1, yb + 0.3))
    classical((4.85, ym - 0.3), (5.9, yb + 0.3))
    note((0.95, (ym + yb) / 2), [Bell pair], at: "east")
    note((2.65, yt + 0.3), [CNOT])
    note((4.3, yt + 0.3), [measure #mono("a")])
    note((4.1, ym - 0.3), [measure #mono("b")], at: "north")
    note((6.6, yb - 0.3), [corrections], at: "north")
    note((0.9, yt + 0.12), [Alice])
    note((3.3, yb + 0.12), [Bob])
  })
  content((W - 0.3, TH - 0.75), anchor: "north-east", box(width: 8.6cm, align(left, text(size: 0.82em)[
    Alice's qubit $psi$ reaches Bob through a Bell pair, two measurements
    (outcomes #mono("a"), #mono("b")) and two corrections; dotted arrows carry the classical bits.
    #v(3pt)
    *Goal:* protocol $eq.quest$ plain wire, for each outcome.
    #v(3pt)
    *Engine* (#mono("ZX_ABSORBED"), explicit ZX axioms): all four outcomes proved in one
    round with 1–2 rule matches\; every other step is a canonizer.
    Below: the replay chain for #mono("a = b = 1").
  ])))

  // the replay chain
  let y0 = -0.4
  let X(i) = i * (SW + 0.4)
  let step(i, n, head, kind, body) = {
    let x0 = X(i)
    panel((x0, y0), (x0 + SW, y0 - SH), n: n, head)
    content((x0 + SW - 0.2, y0 - 0.33), anchor: "east", text(size: 0.72em, fill: pal.accent, kind))
    content((x0 + SW / 2, y0 - SH + 0.42), box(width: (SW - 0.3) * 1cm, align(center, small(body))))
  }

  // b · colour change: H ; X-effect = Z-effect
  step(0, "b", [colour change], [rule], [#mono("H") then an X-effect is a Z-effect])
  group({
    translate((0.25, y0 - SH + 0.85))
    let (yt, ym, yb) = (1.85, 1.2, 0.55)
    line((0, yt), (2.05, yt), stroke: ws)
    swire((0.55, (ym + yb) / 2), (0.95, ym))
    swire((0.55, (ym + yb) / 2), (0.95, yb))
    line((0.95, ym), (2.05, ym), stroke: ws)
    line((0.95, yb), (4.0, yb), stroke: ws)
    line((1.3, ym), (1.3, yt), stroke: ws)
    spider((0.55, (ym + yb) / 2), "z", r: 0.17)
    spider((1.3, ym), "z", r: 0.17)
    spider((1.3, yt), "x", r: 0.17)
    spider((2.05, yt), "x", label: ph($a pi$), r: 0.24)
    spider((2.05, ym), "z", label: ph($b pi$), r: 0.24)
    spider((2.75, yb), "z", label: ph($b pi$), r: 0.24)
    spider((3.45, yb), "x", label: ph($a pi$), r: 0.24)
  })

  // c · spider fusion: one green and one red component, phases add
  step(1, "c", [spider fusion], [canonizer], [connected same-colour spiders merge; $b pi + b pi equiv 0$])
  group({
    translate((X(1) + 0.25, y0 - SH + 0.85))
    line((0, 1.8), (1.9, 1.8), stroke: ws)
    swire((1.0, 0.95), (1.9, 1.5))
    swire((1.0, 0.95), (2.0, 0.55))
    line((2.0, 0.55), (4.0, 0.55), stroke: ws)
    bezier((1.9, 1.5), (1.9, 1.8), (2.15, 1.5), (2.15, 1.8), stroke: ws)
    spider((2.1, 1.65), "x", label: ph($a pi$), r: 0.24)
    spider((1.0, 0.95), "z", r: 0.17)
    spider((3.1, 0.55), "x", label: ph($a pi$), r: 0.24)
  })

  // d · snake yank: the cap and cup straighten into a wire
  step(2, "d", [snake yank], [canonizer], [the cap–cup pair straightens into one wire])
  group({
    translate((X(2) + 0.25, y0 - SH + 0.85))
    line((0, 1.2), (4.0, 1.2), stroke: ws)
    spider((1.15, 1.2), "x", label: ph($a pi$), r: 0.24)
    spider((2.0, 1.2), "z", r: 0.17)
    spider((2.85, 1.2), "x", label: ph($a pi$), r: 0.24)
  })

  // e · fusion again: identity
  step(3, "e", [spider fusion], [canonizer], [$a pi + a pi equiv 0$: #text(fill: pal.ok, weight: "bold")[the plain wire]])
  group({
    translate((X(3) + 0.25, y0 - SH + 0.85))
    line((0.3, 1.2), (3.7, 1.2), stroke: ws)
    content((0.3, 1.2), $psi$, anchor: "east", padding: 0.06)
    content((3.7, 1.2), $psi$, anchor: "west", padding: 0.06)
  })

  for i in (0, 1, 2) {
    let xa = X(i) + SW - 0.05
    line((xa, y0 - SH / 2 - 0.1), (xa + 0.5, y0 - SH / 2 - 0.1), stroke: (paint: pal.fg, thickness: 1pt),
      mark: (end: ">", fill: pal.fg, scale: 0.7))
  }
})
