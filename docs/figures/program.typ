// The running dataflow example, drawn as string diagrams (local coordinates, ≈ 5.6 × 3.3).
//   y1 = (a * 2) / 2        y2 = a * 2 + b
// Wire ids are the ones `lower` assigns when both outputs go into one carrier.
#import "style.typ": *

#let lab(pos, body, at: "east") = {
  import cetz.draw: content
  content(pos, text(size: 0.95em, body), anchor: at, padding: 0.08)
}
#let id-lab(pos, id, at: "south") = wire-label(pos, mono(id), at: at)
#let ws = wire-stroke

// as written: two separate a*2 cells, each with its own constant
#let prog-lowered(ids: true) = {
  import cetz.draw: *
  let ya = 2.93
  let yb = 0.62
  let m1 = (1.8, 2.75)
  let m2 = (1.8, 1.25)
  let dv = (3.6, 2.57)
  let ad = (3.6, 0.8)
  lab((0, ya), $a$)
  lab((0, yb), $b$)
  line((0, ya), in-port(m1, 0), stroke: ws)
  copy-dot((0.42, ya))
  swire((0.42, ya), in-port(m2, 0))
  const((1.06, 2.57), [2])
  line((1.26, 2.57), in-port(m1, 1), stroke: ws)
  const((1.06, 1.07), [2])
  line((1.26, 1.07), in-port(m2, 1), stroke: ws)
  gate(m1, $times$)
  gate(m2, $times$)
  line(out-port(m1), in-port(dv, 0), stroke: ws)
  const((2.86, 2.39), [2])
  line((3.06, 2.39), in-port(dv, 1), stroke: ws)
  gate(dv, $div$)
  swire(out-port(m2), in-port(ad, 0))
  line((0, yb), in-port(ad, 1), stroke: ws)
  gate(ad, $+$)
  line(out-port(dv), (5.1, 2.57), stroke: ws)
  line(out-port(ad), (5.1, 0.8), stroke: ws)
  lab((5.1, 2.57), $y_1$, at: "west")
  lab((5.1, 0.8), $y_2$, at: "west")
  if ids {
    id-lab((0.2, ya + 0.02), "18")
    id-lab((0.2, yb + 0.02), "23")
    id-lab((2.65, 2.77), "20")
    id-lab((2.45, 1.27), "25")
    id-lab((4.45, 2.59), "22")
    id-lab((4.45, 0.82), "26")
  }
}

// after congruence: one shared a*2 cell, fanned out to both consumers
#let prog-shared(redexes: false, op: $times$, k: [2]) = {
  import cetz.draw: *
  let ya = 2.75
  let yb = 0.62
  let m = (1.5, 2.57)
  let dv = (3.7, 2.75)
  let ad = (3.7, 0.8)
  lab((0, ya), $a$)
  lab((0, yb), $b$)
  if redexes {
    rect((0.86, 2.05), (2.06, 3.16), radius: 0.18,
      stroke: (paint: pal.twist, thickness: 1.2pt, dash: (3pt, 2pt)), fill: none)
    rect((0.72, 1.9), (4.2, 3.35), radius: 0.24,
      stroke: (paint: pal.accent, thickness: 1.2pt, dash: (3pt, 2pt)), fill: none)
  }
  line((0, ya), in-port(m, 0), stroke: ws)
  const((0.75, 2.39), k)
  line((0.95, 2.39), in-port(m, 1), stroke: ws)
  gate(m, op)
  copy-dot((2.2, 2.57))
  line(out-port(m), (2.2, 2.57), stroke: ws)
  swire((2.2, 2.57), in-port(dv, 0))
  swire((2.2, 2.57), in-port(ad, 0))
  const((2.98, 2.3), [2])
  swire((3.18, 2.3), in-port(dv, 1))
  gate(dv, $div$)
  line((0, yb), in-port(ad, 1), stroke: ws)
  gate(ad, $+$)
  line(out-port(dv), (5.1, 2.75), stroke: ws)
  line(out-port(ad), (5.1, 0.8), stroke: ws)
  lab((5.1, 2.75), $y_1$, at: "west")
  lab((5.1, 0.8), $y_2$, at: "west")
}

// the reduced program: y1 is a itself, y2 = (a << 1) + b
#let prog-reduced() = {
  import cetz.draw: *
  let ya = 2.75
  let yb = 0.62
  let m = (2.1, 1.25)
  let ad = (3.7, 0.8)
  lab((0, ya), $a$)
  lab((0, yb), $b$)
  line((0, ya), (5.1, ya), stroke: ws)
  copy-dot((0.55, ya))
  swire((0.55, ya), in-port(m, 0))
  const((1.36, 1.07), [1])
  line((1.56, 1.07), in-port(m, 1), stroke: ws)
  gate(m, text(size: 0.9em, $<<$))
  swire(out-port(m), in-port(ad, 0))
  line((0, yb), in-port(ad, 1), stroke: ws)
  gate(ad, $+$)
  line(out-port(ad), (5.1, 0.8), stroke: ws)
  lab((5.1, ya), $y_1$, at: "west")
  lab((5.1, 0.8), $y_2$, at: "west")
}
