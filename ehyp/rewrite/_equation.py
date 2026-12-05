"""
``ehyp.rewrite._equation`` — the ``Equation`` wrapper.

An ``Equation`` is the **prove-able** statement ``L ≅ R``. It wraps **two directed
``Rule``s** (``_fwd : L⤳R`` and ``_bwd : R⤳L``) —
the engine only ever sees directed rules; the undirected wrapper carries the
prove/draw/print surface. It is NOT a ``discopy.drawing.Equation`` subclass; it
*uses* that class only as a render-time helper (`draw`/`draw_proof`).

``Equation.prove(enrichment=…)`` is the one eager crossing: it
lowers both sides into a fresh ``Carrier`` SHARING their boundary, runs the
saturate loop, and records the verdict + (when proofs are on) the proof.
Authoring + the verb chain are LAZY; ``prove`` is where evaluation happens.
"""
from __future__ import annotations

from typing import Any

from ehyp.rewrite import Rule


class ProveNotCalled(RuntimeError):
    """Raised by ``draw_proof``/``print_proof`` before ``prove`` has run."""


class Equation:
    """An undirected, prove-able equation ``lhs ≅ rhs`` (wraps two ``Rule``s)."""

    def __init__(
        self, lhs, rhs, *, name: str = "eq", ref: str = "",
        theory: Any = None,
    ) -> None:
        self.name = name
        self.ref = ref
        self.theory = theory
        # Materialise the two directed rules the engine consumes.
        self._fwd = Rule(lhs, rhs, name=f"{name}_fwd", equiv=True)
        self._bwd = Rule(rhs, lhs, name=f"{name}_bwd", equiv=True)
        # Caches, filled by prove().
        self._carrier = None
        self._proof = None
        self._proven: bool | None = None

    # ─── the two sides ───────────────────────────────────────────────────────
    @property
    def lhs(self):
        return self._fwd.lhs

    @property
    def rhs(self):
        return self._fwd.rhs

    def into_rules(self) -> tuple[Rule, Rule]:
        """The two directed rules, for flattening into a ``Theory``."""
        return (self._fwd, self._bwd)

    @property
    def proven(self) -> bool:
        """Whether the most recent ``prove`` established ``lhs ≅ rhs``."""
        return bool(self._proven)

    @property
    def proof(self):
        """The cached ``ProofTree`` (or None) from the last ``prove``."""
        return self._proof

    @property
    def carrier(self):
        """The cached Carrier from the last ``prove`` (the saturated store)."""
        return self._carrier

    # ─── prove — the one eager crossing ──────────────────────────────────────
    def prove(self, *, enrichment: Any = None, fuel: int = 64) -> "Equation":
        """Lower both sides (sharing boundary) into a fresh Carrier, saturate,
        record the verdict. Returns ``self`` for chaining. The two sides share
        their boundary variables so REBUILD's congruence (and any AC absorption
        carried by the enrichment) can connect them."""
        from ehyp.core import Carrier
        from ehyp.functors.diagram_carrier import lower

        carrier = Carrier(self.theory, enrichment=enrichment, proofs=True)
        env: dict = {}
        l_frame = lower(carrier, self.lhs, wire_env=env)
        r_frame = lower(carrier, self.rhs, wire_env=env)
        carrier.saturate(fuel=fuel)
        lid, rid = int(l_frame[0]), int(r_frame[0])
        self._carrier = carrier
        self._proven = carrier.equiv(lid, rid)
        self._proof = carrier.explain(lid, rid) if self._proven else None
        # Enrich the Proof with its SOURCE diagrams + theory so ``.draw`` can render
        # the genuine reduction chain (distinct intermediates), not just the
        # certificate-endpoint fallback. (The one place these ingredients live.)
        if self._proof is not None:
            self._proof.lhs_diagram = self.lhs
            self._proof.rhs_diagram = self.rhs
            self._proof.enrichment = enrichment
            self._proof.name = self.name
        return self

    # ─── rendering (discopy.drawing.Equation as a helper) ────────────────────
    def _draw_eq(self, *terms, **kw):
        from discopy.drawing import Equation as _DrawEq
        return _DrawEq(*terms).draw(**kw)

    def draw(self, **kw):
        """Draw ``lhs = rhs`` (the statement)."""
        return self._draw_eq(self.lhs, self.rhs, **kw)

    def draw_proof(self, **kw):
        """Draw the PROOF — a single equation figure with the rule name on each
        arrow (delegates to ``Proof.draw``). Requires a successful ``prove``."""
        if self._proven is None:
            raise ProveNotCalled(f"call {self.name}.prove(...) first")
        if not self._proven or self._proof is None:
            raise ProveNotCalled(f"{self.name}: not proved — nothing to draw")
        return self._proof.draw(**kw)

    def print_proof(self) -> str:
        """A readable text proof: the ``Proof``'s labelled reduction chain."""
        if self._proven is None:
            raise ProveNotCalled(f"call {self.name}.prove(...) first")
        if not self._proven:
            return f"{self.name}: {self.lhs} ≇ {self.rhs}  (NOT proved)"
        if self._proof is None:
            return f"{self.name}: {self.lhs} ≅ {self.rhs}  (reflexivity)"
        return (f"{self.name}: {self.lhs} ≅ {self.rhs}\n"
                f"  {self._proof.chain_str()}")

    def _repr_markdown_(self) -> str:
        """Rich notebook repr: the drawn/labelled proof when proved."""
        if self._proven and self._proof is not None:
            return self._proof._repr_markdown_()
        status = "unproved" if self._proven is False else "not yet proved"
        return f"**Equation** `{self.name}` — {status}"

    def __repr__(self) -> str:
        status = "?" if self._proven is None else ("proved" if self._proven else "unproved")
        return f"Equation({self.name!r}, {status})"


__all__ = ["Equation", "ProveNotCalled"]
