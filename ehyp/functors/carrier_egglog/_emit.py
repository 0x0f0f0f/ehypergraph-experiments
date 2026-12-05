"""Emit egglog source from a Theory + diagram-pair.

Algorithm:
  1. Walk the theory's rules, the LHS+RHS diagrams; collect all distinct
     op-symbols and their arities (n_in).
  2. Emit a `datatype T` with one constructor per (op, arity) pair PLUS one
     `Const` constructor for variables.
  3. Emit `(rewrite lhs rhs)` (or two directed rewrites for `equiv=True`)
     per rule, walking the discopy diagrams recursively.
  4. Emit `(let)` bindings for the LHS and RHS diagrams.
  5. Emit `(run K)` + `(check (= lhs rhs))`.

The walk is coarity-1 only.
"""
from __future__ import annotations

from typing import Iterable

from discopy.monoidal import Diagram


def _sanitize(name: str) -> str:
    """Make a name egglog-safe — only alnum + underscore allowed in identifiers."""
    out = []
    for c in str(name):
        if c.isalnum() or c == "_":
            out.append(c)
        else:
            out.append("_")
    s = "".join(out)
    # Egglog identifiers must start with a letter.
    if s and not s[0].isalpha():
        s = "x" + s
    return s or "x"


def _collect_ops(diagrams: Iterable[Diagram]) -> dict[tuple[str, int], str]:
    """Walk every diagram; record (op_name, n_in) → egglog-safe ctor name."""
    ops: dict[tuple[str, int], str] = {}
    for d in diagrams:
        for box in d.boxes:
            op_name = str(box.name)
            n_in = len(box.dom)
            key = (op_name, n_in)
            if key not in ops:
                ctor = _sanitize(op_name).capitalize()
                if n_in == 0:
                    ctor = f"Const_{ctor}"
                if ctor in ops.values():
                    ctor = f"{ctor}_{len(ops)}"
                ops[key] = ctor
    return ops


def _collect_vars(diagrams: Iterable[Diagram]) -> set[str]:
    """Collect all VarTy names from the diagrams' input boundaries."""
    out: set[str] = set()
    for d in diagrams:
        for ob in d.dom.inside:
            n = str(ob.name)
            if n.startswith("?"):
                n = n[1:]
            out.add(n)
    return out


def _walk(d: Diagram, ops: dict, var_to_egg: dict) -> str:
    """Emit an egglog s-expression for a coarity-1 diagram.

    `var_to_egg[var_name]` is the egglog symbol for a leaf (e.g. `"a"` or `x_var`).
    """
    # Identity wire → look up the name.
    if not d.boxes:
        if len(d.dom) != 1:
            raise ValueError("coarity-1 walk: unexpected wire shape")
        n = str(d.dom.inside[0].name)
        if n.startswith("?"):
            n = n[1:]
        return var_to_egg[n]

    # Walk the boxes in order, keeping one egglog expression per wire of the current
    # frame; for a coarity-1 sequential layout the last box is the root.
    frame: list[str] = []
    for ob in d.dom.inside:
        n = str(ob.name)
        if n.startswith("?"):
            n = n[1:]
        frame.append(var_to_egg[n])

    for box, off in zip(d.boxes, d.offsets):
        n_box_in = len(box.dom)
        n_box_out = len(box.cod)
        op_name = str(box.name)
        ctor = ops[(op_name, n_box_in)]
        # Build the s-expr for this box application.
        args = frame[off : off + n_box_in]
        if n_box_in == 0:
            expr = f"({ctor})"
        else:
            expr = f"({ctor} {' '.join(args)})"
        # Replace consumed slice with the new expression (coarity-1: one out).
        if n_box_out == 1:
            frame = frame[:off] + [expr] + frame[off + n_box_in:]
        else:
            # Only coarity-1 is supported.
            raise NotImplementedError(
                f"coarity-1 only in egglog emitter (got coarity={n_box_out})"
            )

    if len(frame) != 1:
        raise ValueError(f"coarity-1 walk produced frame {frame}; expected 1 element")
    return frame[0]


def emit_egglog(
    rules: list,            # iterable of ehyp.rewrite.Rule
    lhs_diagram: Diagram,
    rhs_diagram: Diagram,
    *,
    fuel: int = 16,
) -> str:
    """Emit a complete egglog program checking `(= lhs rhs)` under the rules.

    Args:
        rules: list of ``ehyp.rewrite.Rule`` (each with .lhs, .rhs, .equiv).
        lhs_diagram, rhs_diagram: the two diagrams to test for equivalence.
        fuel: number of saturation rounds.

    Returns:
        A string with the complete egglog source.
    """
    all_diagrams: list[Diagram] = [lhs_diagram, rhs_diagram]
    for r in rules:
        all_diagrams.append(r.lhs)
        all_diagrams.append(r.rhs)

    ops = _collect_ops(all_diagrams)
    var_names = sorted(_collect_vars(all_diagrams))

    lines: list[str] = []
    lines.append(";; Generated egglog program — differential oracle.")
    lines.append(";; Tests whether `lhs ≡ rhs` under the supplied rules.")
    lines.append("")

    # Datatype declaration.
    lines.append("(datatype T")
    # Const constructor for vars (string-tagged).
    lines.append("  (Const String)")
    # One constructor per (op, arity).
    for (op_name, n_in), ctor in ops.items():
        if n_in == 0:
            # Nullary — already a constructor with no args.
            lines.append(f"  ({ctor})")
        else:
            args = " ".join(["T"] * n_in)
            lines.append(f"  ({ctor} {args})")
    lines.append(")")
    lines.append("")

    # Rewrites.
    for r in rules:
        # Pattern vars use lowercase letters; we'll use the VarTy names directly.
        pattern_vars = sorted(_collect_vars([r.lhs, r.rhs]))
        var_env = {v: v for v in pattern_vars}
        lhs_src = _walk(r.lhs, ops, var_env)
        rhs_src = _walk(r.rhs, ops, var_env)
        lines.append(f";; rule {r.name}: equiv={getattr(r, 'equiv', False)}")
        lines.append(f"(rewrite {lhs_src} {rhs_src})")
        if getattr(r, "equiv", False):
            lines.append(f"(rewrite {rhs_src} {lhs_src})")
        lines.append("")

    # Diagram bindings — concrete vars become Const "name".
    concrete_env = {v: f'(Const "{v}")' for v in var_names}
    # Pattern variables from rules are tracked separately; here we use concrete.
    lhs_src = _walk(lhs_diagram, ops, concrete_env)
    rhs_src = _walk(rhs_diagram, ops, concrete_env)
    lines.append(";; diagrams as `let` bindings (egglog `let` for top-level expressions).")
    lines.append(f"(let lhs {lhs_src})")
    lines.append(f"(let rhs {rhs_src})")
    lines.append("")

    # Run + check.
    lines.append(f"(run {fuel})")
    lines.append("(check (= lhs rhs))")

    return "\n".join(lines) + "\n"


__all__ = ["emit_egglog"]
