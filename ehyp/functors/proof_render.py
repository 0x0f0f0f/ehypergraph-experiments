"""
``ehyp.functors.proof_render`` — the discopy render backend for ``core.Proof``.

``core`` never imports ``functors``; instead this module installs ``Proof``'s
``.draw``/``.replay``/mimebundle via ``core.set_render_backend`` (the late-bound
plug, called from ``functors/__init__``). It is the only place the proof surface
crosses numpy/discopy — the drawn proof is a single discopy figure with the rule
name on each arrow.

Two draw sources, matching ``Proof``'s two views (SEMANTICS §14.1, store-side vs extracted):
  * RICH — when the ``Proof`` carries its source diagrams + theory (built by a
    user-facing ``prove``), the chain is a genuine destructive reduction
    ``forward_replay`` with distinct intermediate diagrams and per-step rule labels.
  * FALLBACK — a bare ``Carrier.explain`` proof has only wires; we extract the
    certificate's endpoint diagrams from the (saturated) carrier. Faithful but the
    intermediates may already have collapsed to a normal form.
"""
from __future__ import annotations

from typing import Any


def _arrow_symbol(kind: str, label: str) -> str:
    """The text drawn on the arrow between two diagrams. A ``structural``
    (canonizer-absorbed) step gets a trailing ``*``."""
    mark = "" if kind == "rule" else "*"
    return f"   ─[{label}{mark}]→   "


def _replay_proof(proof, *, max_steps: int = 64):
    """Return a ``ReplayChain`` for ``proof`` — the forward destructive reduction
    (rich) or a certificate-endpoint extraction (fallback)."""
    from ehyp.functors.proof_replay import (
        ReplayChain, ReplayStep, forward_replay,
    )

    # RICH — the source diagrams + theory are present (a user-facing prove()).
    if (proof.lhs_diagram is not None and proof.rhs_diagram is not None
            and proof.theory is not None):
        enrichment = proof.enrichment
        if enrichment is None and proof.carrier is not None:
            enrichment = getattr(proof.carrier, "_enrichment", None)
        return forward_replay(proof.theory, proof.lhs_diagram, proof.rhs_diagram,
                              enrichment=enrichment, max_steps=max_steps)

    # FALLBACK — extract endpoint diagrams from the carrier for each micro-step.
    from ehyp.core.proof import ProofOp
    from ehyp.functors.carrier_diagram import extract_diagram

    if proof.carrier is None:
        raise ValueError(
            "Proof.replay/draw needs either source diagrams (from a user-facing "
            "prove()) or a carrier to extract from."
        )
    start = extract_diagram(proof.carrier, proof.lhs)
    steps = [ReplayStep(kind="start", label="", diagram=start)]
    for s in proof.steps:
        if s.op is ProofOp.REFL:
            continue
        kind = "rule" if s.op is ProofOp.APPLY else "structural"
        tgt = s.tgt[0] if s.tgt else proof.rhs
        steps.append(ReplayStep(
            kind=kind, label=s.label or s.op.value,
            diagram=extract_diagram(proof.carrier, int(tgt)),
        ))
    reached = steps[-1].diagram
    return ReplayChain(steps=steps, verified=True, reached=reached)


def _proof_to_drawing(proof, **replay_kw):
    """Fold the replay chain into ONE discopy ``Drawing`` — ``D₀`` then each
    ``Dᵢ`` added with its rule name as the inter-diagram symbol (per-arrow labels,
    unlike discopy's single-symbol ``Equation``)."""
    chain = _replay_proof(proof, **replay_kw)
    steps = chain.steps
    result = steps[0].diagram.to_drawing()
    for s in steps[1:]:
        result = result.add(s.diagram.to_drawing(),
                            _arrow_symbol(s.kind, s.label), 1)
    return result, chain


def _draw_proof(proof, *, path=None, max_steps: int = 64, **params):
    """Draw ``proof`` as a SINGLE figure: ``⟦L⟧ ─[r₁]→ ⟦i⟧ ─[r₂]→ ⟦R⟧``."""
    drawing, _chain = _proof_to_drawing(proof, max_steps=max_steps)
    return drawing.draw(path=path, **params)


def _proof_mimebundle(proof, include, exclude):
    """Rich inline repr for Jupyter/marimo: the drawn proof as PNG, plus the
    markdown chain as a text fallback. Best-effort — any render failure falls back
    to ``None`` so the frontend uses ``Proof._repr_markdown_``."""
    bundle: dict[str, Any] = {"text/markdown": proof._repr_markdown_()}
    try:
        import os
        import tempfile

        drawing, _chain = _proof_to_drawing(proof)
        fd, tmp = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        try:
            drawing.draw(path=tmp)
            with open(tmp, "rb") as fh:
                bundle["image/png"] = fh.read()
        finally:
            os.unlink(tmp)
    except Exception:
        # No figure this time — the markdown chain still renders.
        return bundle if bundle.get("text/markdown") else None
    return bundle


# ── Enrichment Descent (SEMANTICS §10.6) ────────────────────────────────────

def _explicit_rung(enrichment):
    """The de-absorbed (explicit) rung one step down: the same enrichment with the
    absorbing supplied structure stripped, so its canonizers empty and the doctrine's
    laws fire as explicit generator rewrites instead of silent absorption. Keeps the
    leg symmetry + sign structure (``symmetric``/``colours_on_sign``) — only the
    fusion/duals/trace absorption is removed. Generic (reads ``Supply`` fields, no
    doctrine name)."""
    from dataclasses import replace
    W = enrichment.W
    stripped = replace(W, frobenius=(), comonoid="", duals=False, trace=False,
                       absorb_pi_commute=False, involutions=())
    return replace(enrichment, W=stripped)


def _descend_proof(proof, descend_to=None):
    """De-absorb ``proof``'s ``*`` steps into explicit generator firings (a granular
    proof). Enrichment Descent, SEMANTICS §10.6:

      1. **`opaquify`** — hide the doctrine's structural generators (spiders/cups/caps)
         as opaque boxes and re-prove the goal at the SYMMETRIC base rung under the
         `opaquify`-ed relevant sub-theory (a smaller axiom bag; the canonizer can no
         longer silently fuse, so the explicit axioms fire).
      2. **fallback** — if opaquify does not converge (a too-small sub-theory), try the
         plain lower-rung re-prove (strip absorption from ``W``).
      3. **trust the certificate** — if neither converges, return the original
         (the absorbed ``(σ,v)`` certificate stands; ``expandable=False``)."""
    if (proof.lhs_diagram is None or proof.rhs_diagram is None
            or proof.theory is None):
        raise ValueError(
            "Proof.descend needs the source diagrams — use a user-facing prove()."
        )
    enr = proof.enrichment
    if enr is None and proof.carrier is not None:
        enr = getattr(proof.carrier, "_enrichment", None)

    from ehyp.rewrite._equation import Equation

    # (1) opaquify descent — the granular diagram-level strategy.
    if descend_to is None and enr is not None:
        from ehyp.functors.opaquify import (
            enrichment_opaque_generators, opaquify, relevant_subtheory,
        )
        import ehyp.core as _C
        opaque = enrichment_opaque_generators(enr)
        if opaque:
            sub = relevant_subtheory(proof.theory, opaque)
            eq = Equation(opaquify(proof.lhs_diagram, opaque),
                          opaquify(proof.rhs_diagram, opaque),
                          name=f"{proof.name}⊘", theory=sub).prove(
                enrichment=_C.SYMMETRIC)
            if eq.proven and eq.proof is not None:
                return eq.proof

    # (2) fallback — plain lower-rung re-prove.
    rung = descend_to if descend_to is not None else _explicit_rung(enr)
    eq = Equation(proof.lhs_diagram, proof.rhs_diagram,
                  name=f"{proof.name}↓", theory=proof.theory).prove(enrichment=rung)
    if eq.proven and eq.proof is not None:
        return eq.proof
    return proof            # (3) non-convergent → trust the certificate


def install() -> None:
    """Register the render backend on ``core.Proof`` (called by functors/__init__)."""
    from ehyp.core.proof import set_render_backend
    set_render_backend(draw=_draw_proof, replay=_replay_proof,
                       mimebundle=_proof_mimebundle, descend=_descend_proof)


__all__ = ["install"]
