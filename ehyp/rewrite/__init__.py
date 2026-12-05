"""
``ehyp.rewrite`` — the rewrite-syntax surface (`SEMANTICS §5–6`).

A free monoidal n-category **built on top of** ``discopy.monoidal``: the single
syntactic surface users author against. Builds diagrams, rules, equations,
theories. **No lowering.** No ``core`` import. No numpy. The diagram→carrier
lowering is the functor ``functors/diagram_carrier/``, not here.

Generators — schematic variables (`SEMANTICS §5`; cf. ``alifib::Tag::Hole``):

    VarTy(x)             = Hole(0, x)              wire-hole  ``?x : X``  → ``Ty``
    VarBox(x, dom, cod)  = Hole(1, x, dom, cod)    box-hole   ``?f : n→m`` → ``Box``

A wire-hole is matched **by interface position** in the rule's boundary, not by name
(cf. ``alifib`` aux/id.rs ``Tag::Hole(HoleId)``); box-holes currently match by name
(`docs/SEMANTICS.md` Status issue 8). No 2-cell "sub-diagram hole" — `SEMANTICS §5`'s
grammar lists only the two shapes above.

Algebraic ops (idiomatic discopy):

    f >> g    sequential ``;``         f @ g    parallel ``⊗``
    Id(ty)    identity                 empty()  the empty diagram

The semantic ``+`` (e-class hom-join, `SEMANTICS §6.2`) is **NOT** a syntactic
primitive: it is the EQUALITY primitive ``a ≈[σ,v] b`` consumed at engine-level
via ``equation``/``rule``. Author "these two diagrams are equal" as
``equation(a, b)``; the engine materialises the ``+`` (a ⊥-row in the carrier).

Rule language (`SEMANTICS §5`):

    rule(lhs, rhs, name=…, body=…)     directed 2-cell  L ⤳ R   (DPO span;
                                       ``body`` = datalog conjunctive premises)
    equation(lhs, rhs, name=…)         undirected  L = R  (``equiv=True``)
    rulestr("x + y", "y + x")          authored from quoted Python expressions
    theory(*rules, name=…)             a theory = a set of rules

Cite: ``[selinger]``, discopy (github.com/discopy/discopy; ``cat.Box(name, dom, cod,
data)``), alifib (github.com/ahadziha/alifib; the one-shape ``Tag::Hole``); `SEMANTICS §5–6`.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import Optional, Sequence, Tuple

from discopy.monoidal import Box, Diagram, Id, Ty

# Operator-symbol tables — shared with the tracer (``_operator_syms.py``); a
# leaf module (dicts only), so importing at top is non-circular.
from ehyp.rewrite._operator_syms import BINOP_SYM as _BINOP_SYM
from ehyp.rewrite._operator_syms import UNARYOP_SYM as _UNARYOP_SYM


# ---------------------------------------------------------------------------
# Holes — `SEMANTICS §5` (wire-hole, box-hole) ; `alifib::Tag::Hole`
# ---------------------------------------------------------------------------

_VARTY_PREFIX = "?"
"""A ``Ty`` whose name starts with ``?`` is a wire variable, matched by position."""


def VarTy(name: str) -> Ty:
    """A wire-hole ``?x : X`` = ``Hole(0, name)``. Returns a discopy ``Ty``."""
    return Ty(f"{_VARTY_PREFIX}{name}")


def is_var_ty(ty: Ty) -> bool:
    """True iff every object in ``ty.inside`` is a ``?``-prefixed wire variable."""
    return len(ty.inside) > 0 and all(
        str(ob.name).startswith(_VARTY_PREFIX) for ob in ty.inside
    )


class HoleBox(Box):
    """A box-hole ``?f : n→m`` — a 2nd-order metavariable. A discopy ``Box`` flagged
    ``is_hole`` so the lowering functor knows it is an interface cell (`SEMANTICS §5`).
    ``var_name`` is the schematic name."""

    def __init__(self, name: str, dom: Ty, cod: Ty) -> None:
        super().__init__(name, dom, cod)
        self.is_hole = True
        self.var_name = str(name)


def Hole(layer: int, name: str, dom: Optional[Ty] = None, cod: Optional[Ty] = None):
    """The one hole constructor (`SEMANTICS §5`; ``alifib::Tag::Hole``). ``layer`` is
    the cell-dimension: ``0`` → ``VarTy`` (wire-hole ``?x:X``); ``1`` → ``VarBox``
    (box-hole ``?f:n→m``). Higher layers are not part of the grammar."""
    if layer == 0:
        return VarTy(name)
    if layer == 1:
        if dom is None or cod is None:
            raise ValueError(f"Hole(layer=1, {name!r}) needs dom and cod")
        return HoleBox(name, dom, cod)
    raise ValueError(f"hole layer must be 0 or 1 (SEMANTICS §5), got {layer}")


def VarBox(name: str, dom: Ty, cod: Ty) -> HoleBox:
    """A box-hole = ``Hole(1, name, dom, cod)``."""
    return Hole(1, name, dom, cod)


def is_hole(box) -> bool:
    """True iff ``box`` is a ``HoleBox`` (carries ``is_hole=True``)."""
    return bool(getattr(box, "is_hole", False))


def _wire_hole_names(ty: Ty) -> list[str]:
    """The ``?``-prefixed wire-hole names occurring in the objects of ``ty`` (order-preserving)."""
    return [
        str(ob.name) for ob in ty.inside
        if str(getattr(ob, "name", "")).startswith(_VARTY_PREFIX)
    ]


def _all_hole_names(d: Diagram) -> frozenset[str]:
    """Every schematic-variable name in ``d`` — ``?``-wire-holes anywhere on its
    boundary/internal wires, plus box-hole ``var_name``s. This is the pool the DPOI
    interface ``K`` is drawn from (`SEMANTICS §5`)."""
    names = set(_wire_hole_names(d.dom)) | set(_wire_hole_names(d.cod))
    for b in d.boxes:
        names.update(_wire_hole_names(b.dom))
        names.update(_wire_hole_names(b.cod))
        if is_hole(b):
            names.add(str(b.var_name))
    return frozenset(names)


# ---------------------------------------------------------------------------
# OpBox — head-carrying wrapper using discopy's ``data`` slot (the canonical
# extra-payload mechanism, `discopy/cat.py::Box.__init__` data parameter).
# ---------------------------------------------------------------------------

class OpBox(Box):
    """A discopy ``Box`` whose original head symbol (any ``Hashable``) is carried
    through ``data`` — the canonical extra-payload slot in ``discopy.cat.Box``. A
    non-str head (e.g. an ``int`` constant) would lose identity on the term↔diagram
    round-trip if we relied on ``str(name)`` alone; ``data`` preserves it exactly.
    Boxes authored directly as ``discopy.Box`` (string names) need no ``OpBox`` —
    readers fall back to ``box.name``."""

    def __init__(self, sym, dom: Ty, cod: Ty) -> None:
        super().__init__(str(sym), dom, cod, data=sym)

    @property
    def op_sym(self):
        """The faithful op symbol — what ``data`` carries."""
        return self.data


def _op_sym(box):
    """The term head of an op box: its ``data`` if it is an ``OpBox``, else
    ``box.name``."""
    return getattr(box, "data", None) if isinstance(box, OpBox) else box.name


# ---------------------------------------------------------------------------
# Algebraic operations — idiomatic discopy (`>>`, `@`, ``Id`` come from discopy)
# ---------------------------------------------------------------------------

def empty(ty: Ty = Ty()) -> Diagram:
    """The empty diagram on ``ty`` (the monoidal unit ``I`` when ``ty == Ty()``)."""
    return Id(ty)


def identity(ty: Ty) -> Diagram:
    """``id_X`` — the identity on ``ty`` (factory wrapper around ``Id``)."""
    return Id(ty)


# ---------------------------------------------------------------------------
# Coarity-1 (term) fragment helper — `SEMANTICS §4` (the Cartesian collapse)
# ---------------------------------------------------------------------------

def _is_term_fragment(d: Diagram) -> bool:
    """True iff ``d`` lives in the **coarity-1 Cartesian (term) fragment**: every
    input foot is a ``?``-prefixed ``VarTy`` (or none), every box is a coarity-1
    non-hole op, and ``d`` has a single output wire. In this fragment variables are
    by NAME and copy/discard is free, so rule well-formedness becomes
    ``vars(rhs) ⊆ vars(lhs)`` (NOT the strict monoidal ordered-dom equality)."""
    if len(d.cod) != 1:
        return False
    # A dom foot is a term variable iff its object NAME is ``?``-prefixed. Some
    # doctrines use objects without a ``.name`` (e.g. ZX ``PRO`` = bare ints);
    # those are concrete, not VarTy, so the diagram is not in the term fragment.
    if not all(
        str(getattr(ob, "name", ob)).startswith(_VARTY_PREFIX)
        for ob in d.dom.inside
    ):
        return False
    return all((not is_hole(b)) and len(b.cod) == 1 for b in d.boxes)


# ---------------------------------------------------------------------------
# Rule language — rule / equation / theory  (`SEMANTICS §5, §6.3`)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Rule:
    """A directed (grade ℓ+1)-cell presented as a **DPOI span** ``L ←l K →r R``
    (`SEMANTICS §5, §6.3`): the two authored sides ``lhs``/``rhs`` plus the
    **interface** ``K`` = the schematic holes they share (:pyattr:`interface`), with
    inclusion legs ``l : K → L`` and ``r : K → R``. ``equiv=True`` makes it an
    undirected equation ``L ≅ R`` (the span and its converse, `SEMANTICS §5`).
    ``body`` carries optional datalog conjunctive premises (a multi-pattern body —
    used at engine level by the relational matcher). ``condition`` is an optional
    ``when=`` guard predicate.

    The leg shapes classify the rule (`SEMANTICS §5`): ``l`` mono ⟺ **left-linear**
    (:pyattr:`is_left_linear` — the pushout complement is unique
    ``[bonchi-iii; baldan-left-linear]``); ``rhs`` holes outside ``K``
    (:pyattr:`fresh_holes`) are the existential/tgd case; a merge (e-class union) is a
    left-linear rule fired at a non-injective *match* ``[baldan-left-linear]``.

    Well-formedness — the doctrine split (`SEMANTICS §4`, `§4.1`): in the
    **Cartesian/term fragment** (coarity-1, ``VarTy`` feet) only
    ``vars(rhs) ⊆ vars(lhs)`` is required (every rhs input hole lies in ``K``); in the
    **monoidal/string-diagram fragment** the strict ordered ``dom``/``cod`` interface
    must match. ``rule.lhs``/``rule.rhs`` stay bona-fide discopy diagrams that compose
    through ``>>``/``@`` like any 2-cell; the equal-boundary ``L ⤳ R`` is the special
    case ``K = ∂L = ∂R``."""

    lhs: Diagram
    rhs: Diagram
    name: str = "rule"
    equiv: bool = False
    body: Tuple[Diagram, ...] = field(default_factory=tuple)
    condition: object = None

    def __post_init__(self):
        if _is_term_fragment(self.lhs) and _is_term_fragment(self.rhs):
            lv = {str(ob.name) for ob in self.lhs.dom.inside}
            rv = {str(ob.name) for ob in self.rhs.dom.inside}
            if not rv <= lv:
                raise ValueError(
                    f"rule {self.name!r}: rhs input holes {rv - lv} are not bound by the lhs "
                    f"(every rhs input hole must lie in the interface K: vars(rhs) ⊆ vars(lhs))"
                )
            return
        if self.lhs.dom != self.rhs.dom or self.lhs.cod != self.rhs.cod:
            raise ValueError(
                f"rule {self.name!r}: lhs and rhs must share dom/cod (the DPOI interface boundary K) "
                f"({self.lhs.dom}->{self.lhs.cod} vs {self.rhs.dom}->{self.rhs.cod})"
            )

    @property
    def dom(self) -> Ty:
        """The shared boundary — ``Rule`` exposes the discopy interface so it can be
        composed (``>>``/``@``) like any 2-cell."""
        return self.lhs.dom

    @property
    def cod(self) -> Ty:
        return self.lhs.cod

    # ─── the DPOI span view (`SEMANTICS §5, §6.3`) ───────────────────────────
    @property
    def interface(self) -> frozenset[str]:
        """The **DPOI interface ``K``** (`SEMANTICS §5`): the schematic holes shared by
        both sides — what the span ``L ←l K →r R`` preserves."""
        return _all_hole_names(self.lhs) & _all_hole_names(self.rhs)

    @property
    def fresh_holes(self) -> frozenset[str]:
        """``R ∖ K`` — holes ``rhs`` mints outside the interface (the existential/tgd
        case, `SEMANTICS §6.5`)."""
        return _all_hole_names(self.rhs) - _all_hole_names(self.lhs)

    @property
    def deleted_holes(self) -> frozenset[str]:
        """``L ∖ K`` — holes present only on the left; a *destructive* firing deletes
        their image via the pushout complement (`SEMANTICS §6.3`)."""
        return _all_hole_names(self.lhs) - _all_hole_names(self.rhs)

    @property
    def is_left_linear(self) -> bool:
        """``l : K → L`` mono — no interface hole is repeated among the LHS input feet.
        Left-linear ⇒ the pushout complement is unique
        ``[bonchi-iii; baldan-left-linear]``; a repeated LHS variable admits
        non-injective matches."""
        feet = _wire_hole_names(self.lhs.dom)
        return len(feet) == len(set(feet))

    def converse(self) -> "Rule":
        """Swap L and R (only meaningful when ``equiv``)."""
        return Rule(
            self.rhs, self.lhs, name=f"{self.name}.converse",
            equiv=self.equiv, body=self.body, condition=self.condition,
        )


def _coerce_diagram(obj) -> Diagram:
    """Accept a discopy ``Diagram`` as-is, or lower a tracer handle via
    ``_trace.to_diagram``. Lazy import so this file loads with `_trace.py` missing."""
    if isinstance(obj, Diagram):
        return obj
    try:
        from ehyp.rewrite import _trace
    except ImportError as e:
        raise TypeError(
            f"syntax: cannot use {type(obj).__name__} as a diagram side "
            f"(tracer not available: {e})"
        ) from e
    return _trace.to_diagram(obj)


def _trace_pair(fn):
    """Run a tracer lambda ``fn(*vars) -> (lhs, rhs)`` with tracer vars bound to
    its parameter names, returning the two traced sides. Lazy import."""
    import inspect
    from ehyp.rewrite import _trace
    params = list(inspect.signature(fn).parameters)
    out = fn(*[_trace.Var(p) for p in params])
    if not (isinstance(out, tuple) and len(out) == 2):
        raise TypeError(f"tracer lambda must return (lhs, rhs), got {out!r}")
    return out


def rule(lhs=None, rhs=None, *, name: str = "rule",
         body: Sequence = (), when=None) -> Rule:
    """A directed rule ``lhs ⤳ rhs``. Three authoring forms:

    * **diagrams** — ``rule(lhs_diagram, rhs_diagram)`` (raw discopy syntax);
    * **terms** — ``rule(x + y, y + x)`` with ``x, y`` from :func:`vars` (the tracer);
    * **lambda** — ``rule(lambda x, y: (x + y, y + x))`` (tracer-bound params).
    """
    if callable(lhs) and rhs is None:
        lhs, rhs = _trace_pair(lhs)
    return Rule(
        _coerce_diagram(lhs), _coerce_diagram(rhs),
        name=name, equiv=False,
        body=tuple(_coerce_diagram(b) for b in body),
        condition=when,
    )


def equation(lhs=None, rhs=None, *, name: str = "eq") -> Rule:
    """An undirected equation ``lhs ≅ rhs`` (`SEMANTICS §5`: ``(L ⤳ R) ∧ (R ⤳ L)``;
    ``equiv=True``). This is how authors say "these two diagrams are equal" — the
    semantic ``+`` (the e-class hom-join, `SEMANTICS §6.2`) is materialised at
    engine level by REBUILD, not here. Same authoring forms as :func:`rule`."""
    if callable(lhs) and rhs is None:
        lhs, rhs = _trace_pair(lhs)
    return Rule(
        _coerce_diagram(lhs), _coerce_diagram(rhs),
        name=name, equiv=True,
    )


# ``equation(lhs, rhs)`` builds a single undirected ``Rule`` (``equiv=True``) —
# the value the engine consumes. ``Equation`` (the class) is the prove-able
# wrapper around TWO directed rules with the prove/draw/print surface; it lives
# in ``_equation`` and is re-exported below alongside ``Metalanguage``/``bind``.


# ---------------------------------------------------------------------------
# ``rulestr`` — Python-expression-string authoring (self-contained AST → diagram)
# ---------------------------------------------------------------------------

_SORT = Ty("·")
"""The default coarity-1 output sort (term sorts are erased on collapse — §4)."""


def _ast_to_diagram(node, env) -> Diagram:
    """Convert a Python-expression AST node into a coarity-1 discopy diagram. Names
    become ``Id(VarTy(name))`` feet (and are registered in ``env``); literals become
    nullary ``OpBox`` constants; binary/unary ops become ``OpBox`` with the operator
    symbol as ``data``; calls become ``OpBox`` with the callee name as ``data``."""
    if isinstance(node, ast.Name):
        env.setdefault(node.id, None)
        return Id(VarTy(node.id))
    if isinstance(node, ast.Constant):
        return OpBox(node.value, Ty(), _SORT)
    if isinstance(node, ast.BinOp):
        op_name = type(node.op).__name__
        sym = _BINOP_SYM.get(op_name, op_name)
        left = _ast_to_diagram(node.left, env)
        right = _ast_to_diagram(node.right, env)
        d = left @ right
        return d >> OpBox(sym, d.cod, _SORT)
    if isinstance(node, ast.UnaryOp):
        op_name = type(node.op).__name__
        sym = _UNARYOP_SYM.get(op_name, op_name)
        inner = _ast_to_diagram(node.operand, env)
        return inner >> OpBox(sym, inner.cod, _SORT)
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError(f"rulestr: only Name callees supported, got {ast.dump(node.func)}")
        head = node.func.id
        if not node.args:
            return OpBox(head, Ty(), _SORT)
        d = _ast_to_diagram(node.args[0], env)
        for arg in node.args[1:]:
            d = d @ _ast_to_diagram(arg, env)
        return d >> OpBox(head, d.cod, _SORT)
    raise ValueError(f"rulestr: unsupported AST node {type(node).__name__}: {ast.dump(node)}")


def _parse_expr(src: str) -> Diagram:
    """Parse a Python expression string into a coarity-1 diagram. Names become
    ``VarTy`` feet; binary/unary ops and calls become ``OpBox`` boxes carrying the
    operator/head symbol in ``data``."""
    tree = ast.parse(src, mode="eval")
    env: dict = {}
    return _ast_to_diagram(tree.body, env)


def rulestr(lhs: str, rhs: str, *, name: str = "rule", when=None) -> Rule:
    """Author a rule from quoted Python-expression strings (the AST-quoting DSL).
    Free identifiers become term variables (``VarTy`` feet); literals become nullary
    constants; operators/calls become ``OpBox`` boxes. Example:
    ``rulestr("x + y", "y + x")``."""
    lhs_d = _parse_expr(lhs)
    rhs_d = _parse_expr(rhs)
    return Rule(lhs_d, rhs_d, name=name, equiv=False, condition=when)


# ---------------------------------------------------------------------------
# Theory — a set of rules; itself a (grade ℓ+2)-cell (`SEMANTICS §5`)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Theory:
    """A theory = a set of rules. ``__or__`` is theory union (whole-graph ``∪``).

    ``_renamed`` is the idempotence witness for the alpha pass
    (`ehyp.rewrite._alpha.alpha_rename`). When True, the theory is marked
    scope-resolved (the pass does not mutate diagrams) and re-running
    ``alpha_rename`` is a no-op."""

    rules: Tuple[Rule, ...]
    name: str = "theory"
    _renamed: bool = False

    def __or__(self, other: "Theory") -> "Theory":
        # Union forgets renaming — the resulting rule indices change, so
        # gensyms would conflict; force the caller to re-rename if needed.
        return Theory(
            self.rules + other.rules,
            name=f"{self.name}|{other.name}",
            _renamed=False,
        )


def theory(*rules: Rule, name: str = "theory") -> Theory:
    """Build a theory from rules. ``_renamed`` starts False; the alpha pass
    flips it on success."""
    return Theory(tuple(rules), name=name)


# ---------------------------------------------------------------------------
# Term-authoring re-exports (lazy import of `_trace`)
# ---------------------------------------------------------------------------

def vars(*names):
    """Coarity-1 term variables (lazy import). ``vars("x y")`` or ``vars("x", "y")``;
    each returned handle's ``+``/``*``/``>>``/``@``/``__call__`` builds a coarity-1
    discopy diagram (`ehyp/rewrite/_trace.py`)."""
    from ehyp.rewrite import _trace
    return _trace.vars(*names)


def term(*args, **kwargs):
    """Finalise a tracer expression to a coarity-1 discopy diagram (lazy import)."""
    from ehyp.rewrite import _trace
    return _trace.term(*args, **kwargs)


def alpha_rename(theory: "Theory") -> "Theory":
    """The alpha renamer — re-exported for ergonomics.

    Lazy import to avoid a circular import with ``_alpha.py``."""
    from ehyp.rewrite._alpha import alpha_rename as _impl
    return _impl(theory)


# ─── parametrized surface: Metalanguage[C] + bind + the Equation class ──────
from ehyp.rewrite._equation import Equation, ProveNotCalled  # noqa: E402
from ehyp.rewrite._metalanguage import Metalanguage, bind  # noqa: E402
from ehyp.rewrite._phasevar import PhaseExpr, PhaseVar  # noqa: E402


__all__ = [
    # holes (the two SEMANTICS §5 shapes)
    "Hole", "VarTy", "VarBox", "HoleBox", "is_hole", "is_var_ty",
    # discopy re-exports for convenience
    "Id", "Ty", "Box", "Diagram",
    # algebraic ops
    "empty", "identity", "OpBox",
    # rule language
    "Rule", "rule", "rulestr", "equation", "Theory", "theory",
    # parametrized metalanguage
    "Metalanguage", "bind", "Equation", "ProveNotCalled",
    # alpha renamer
    "alpha_rename",
    # term-authoring (lazy)
    "vars", "term",
    # phase variables (value-var rules)
    "PhaseVar", "PhaseExpr",
]
