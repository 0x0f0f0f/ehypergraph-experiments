"""
``ehyp.rewrite._metalanguage`` — the parametrized lazy syntax category.

``Metalanguage[C]`` is bound to a consumer-chosen ``discopy.<doctrine>`` MODULE.
It is a thin bundle: it builds doctrine-bound ``VarTy``/``HoleBox`` (so holes are
``closed.Ty``/``closed.Box`` subclasses when bound to ``discopy.closed``) and offers
``rule``/``equation``/``theory`` factories. **It holds NO Carrier** — the Carrier
is created by ``Equation.prove`` (the one eager crossing). Everything here is
LAZY (discopy-diagram AST); nothing evaluates.

``bind(module)`` is the entry point (``bind(discopy.frobenius)``).
"""
from __future__ import annotations

import sys
from typing import Any

from discopy.utils import ob_factory as _factory


def _doctrine_box(diagram):
    """The doctrine's ``Box`` class — it lives in the ``Diagram``'s own module
    (``discopy.<doctrine>.Box``)."""
    return sys.modules[diagram.__module__].Box


def _make_holes(Ty, Box):
    """Build ``(VarTy, HoleBox)`` subclassing the doctrine's own ``Ty``/``Box`` so a
    hole in the closed doctrine is a ``closed.Ty``/``closed.Box`` — the parametricity
    is discopy's own (the ``@ob_factory`` pattern), not a new mechanism.
    """
    @_factory
    class _VarTy(Ty):
        """A wire-hole ``?x`` in this doctrine's type system."""

    class _HoleBox(Box):
        """A box-hole ``?f : n→m`` — a 2nd-order metavariable in this doctrine."""

        def __init__(self, name, dom, cod):
            super().__init__(name, dom, cod)
            self.is_hole = True
            self.var_name = str(name)

    return _VarTy, _HoleBox


class Metalanguage[C]:
    """The LAZY syntax category bound to a discopy ``Category`` ``C`` (PEP 695
    generic; unbounded so this module's only discopy dep is the bundle passed
    in). Holds NO Carrier — authoring is fully lazy."""

    def __init__(self, module: C) -> None:
        self.module = module                    # the bound discopy doctrine MODULE
        self.Diagram = module.Diagram
        self.Ty = module.Diagram.ob             # main: Diagram.ob is the doctrine's Ty class
        self.Box = _doctrine_box(module.Diagram)
        self._VarTy, self._HoleBox = _make_holes(self.Ty, self.Box)

    # ─── generators (LAZY — discopy AST in this doctrine) ────────────────────
    def VarTy(self, name: str):
        """A wire-hole ``?name`` typed in this doctrine."""
        return self._VarTy(f"?{name}")

    def HoleBox(self, name: str, dom, cod):
        """A box-hole ``?name : dom→cod`` typed in this doctrine."""
        return self._HoleBox(name, dom, cod)

    # ─── rule / equation / theory (delegate to the module-level builders) ────
    def rule(self, lhs, rhs, *, name: str = "rule", body=(), when=None):
        from ehyp.rewrite import rule as _rule
        return _rule(lhs, rhs, name=name, body=body, when=when)

    def equation(self, lhs, rhs, *, name: str = "eq", ref: str = "", theory: Any = None):
        from ehyp.rewrite._equation import Equation
        return Equation(lhs, rhs, name=name, ref=ref, theory=theory)

    def theory(self, *items, name: str = "theory"):
        from ehyp.rewrite import Rule
        from ehyp.rewrite import theory as _theory
        from ehyp.rewrite._equation import Equation
        rules: list[Rule] = []
        for it in items:
            if isinstance(it, Equation):
                rules.extend(it.into_rules())
            else:
                rules.append(it)
        return _theory(*rules, name=name)

    # ─── verbs — arrows in the lazy category (build AST only, no Carrier) ────
    def saturate(self, theory, lhs, rhs, *, enrichment=None, fuel: int = 64):
        """LAZY ``Saturate`` verb-box (``Ty() → CarrierT``). Builds nothing."""
        from ehyp.rewrite._verbs import Saturate
        return Saturate(theory, lhs, rhs, enrichment=enrichment, fuel=fuel)

    def explain(self):
        from ehyp.rewrite._verbs import Explain
        return Explain()

    def extract(self, cost=None):
        from ehyp.rewrite._verbs import Extract
        return Extract(cost)

    def lean_emit(self):
        from ehyp.rewrite._verbs import LeanEmit
        return LeanEmit()

    def lean_check(self):
        from ehyp.rewrite._verbs import LeanCheck
        return LeanCheck()

    def verify(self, theory=None):
        from ehyp.rewrite._verbs import Verify
        return Verify(theory)

    def minimize(self, cost=None):
        from ehyp.rewrite._verbs import Minimize
        return Minimize(cost)

    def eval(self, chain) -> tuple:
        """The LONE crossing from the LAZY verb chain to EAGER evaluation —
        a plain callable (NOT a Functor). Walks ``chain.boxes`` left-to-right,
        threading the produced value, and returns the tuple of Python results.
        Late-imports ``core``/``functors`` (the same DAG-respecting pattern as
        ``Equation.prove`` — module load stays core-free)."""
        from ehyp.core import Carrier
        from ehyp.core.proof import verify_proof

        st: dict[str, Any] = {}
        results: list[Any] = []
        # A bare Box has no ``.boxes``; normalise to the box list.
        boxes = getattr(chain, "boxes", None) or [chain]
        for box in boxes:
            kind = type(box).__name__
            data = getattr(box, "data", None) or {}
            if kind == "Saturate":
                fuel = data.get("fuel", 64)
                carrier = Carrier(data["theory"], enrichment=data.get("enrichment"),
                                  proofs=True)
                # Arm the matcher: the interpreted ``TheoryMatcher`` fires every
                # coarity-1 rule inside ``carrier.saturate`` (matching + the WRITE
                # that derives RHS terms), recording proof steps. One per-theory
                # ``TheoryMatcher`` covers the coarity-1 fragment (single-op, deep
                # term-derivation, n-ary, repeated-var, cross-op/multi-op LHS, bare-var
                # RHS). When the matcher cannot be armed (see ``_arm_matcher``)
                # ``saturate`` runs canonizer + congruence closure alone — that is the
                # fallback, not a second matcher.
                self._arm_matcher(carrier, data["theory"])
                env: dict = {}
                lid = carrier.intern(data["lhs"], wire_env=env, share_by="occurrence")
                rid = carrier.intern(data["rhs"], wire_env=env, share_by="occurrence")
                carrier.saturate(fuel=fuel)   # canonizer + congruence + rule firing
                st.update(carrier=carrier, lhs_id=lid, rhs_id=rid,
                          lhs=data["lhs"], rhs=data["rhs"])
                results.append(carrier)
            elif kind == "Explain":
                st["proof"] = st["carrier"].explain(st["lhs_id"], st["rhs_id"])
                results.append(st["proof"])
            elif kind == "Verify":
                p = st.get("proof")
                results.append(verify_proof(p) if p is not None else False)
            elif kind in ("Extract", "Minimize"):
                from ehyp.functors import extract_diagram
                diag = extract_diagram(st["carrier"], st["lhs_id"])
                results.append(diag)
            elif kind == "LeanEmit":
                src = self._lean_emit(st)
                st["lean_src"] = src
                results.append(src)
            elif kind == "LeanCheck":
                results.append(self._lean_check(st.get("lean_src", "")))
            else:
                raise TypeError(f"eval: unknown verb {kind!r}")
        return tuple(results)

    @staticmethod
    def _arm_matcher(carrier, theory) -> None:
        """Best-effort: lower ``theory`` into ``carrier`` + build its interpreted
        ``TheoryMatcher`` via ``compile_matcher`` (arms ``carrier._theory_gid`` so
        ``saturate`` fires it, recording proof steps). Covered coarity-1 shapes
        (comm, l2r-assoc) then prove through the matcher. A theory the lowerer/walker cannot
        handle (bind-doctrine generators, exotic shapes) is swallowed and the
        matcher is simply left unarmed: ``saturate`` then proves the goal by
        canonizer + congruence closure alone (a silent-law proof, zero firings)."""
        try:
            from ehyp.functors import lower_theory
            from ehyp.functors.carrier_matcher import compile_matcher
            gid = lower_theory(carrier, theory)
            compile_matcher(carrier, gid)
        except (ValueError, KeyError, AttributeError, TypeError, IndexError):
            pass

    @staticmethod
    def _lean_emit(st) -> str:
        from ehyp.functors.carrier_as_proof_lean import emit, to_source
        doctrine = type(st["lhs"]).__module__.rsplit(".", 1)[-1]
        lf = emit("verb_goal", doctrine=doctrine, lhs=st["lhs"], rhs=st["rhs"])
        return to_source(lf)

    @staticmethod
    def _lean_check(src: str):
        from ehyp.functors.carrier_as_proof_lean import check, lean_available
        return check(src) if lean_available() else None

    def __repr__(self) -> str:
        return f"Metalanguage[{self.module.__name__.rsplit('.', 1)[-1]}]"

    def __eq__(self, other) -> bool:
        return isinstance(other, Metalanguage) and self.module is other.module

    def __hash__(self) -> int:
        return hash(self.module.__name__)


def bind[C](module: C) -> "Metalanguage[C]":
    """Bind the metalanguage to a discopy doctrine MODULE. ``bind(discopy.closed)``
    returns a ``Metalanguage`` whose ``VarTy``/``HoleBox`` live in the closed
    doctrine (built from ``module.Diagram.ob``/``module.Box``)."""
    return Metalanguage(module)


__all__ = ["Metalanguage", "bind"]
