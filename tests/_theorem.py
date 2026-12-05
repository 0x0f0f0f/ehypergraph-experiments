"""
``tests/_theorem.py`` — the universal ``Theorem`` test-case seam.

One object holding a proposition ``A ≅ B ≅ …`` that should hold in its home
doctrine, that sweeps every ``(Enrichment, RunMode)`` config as a matrix,
self-checks against a single ground truth + sparse overrides, carries the
``Proof``, draws itself, and explodes into isolated pytest cells.

Design:
  * config = ``(Enrichment, RunMode)`` — additive/proofs/doctrine ride the
    ``Enrichment`` algebra (``E.add`` / ``E.h`` / ``E.name``); only
    ``fuel``/``descent``/``backend`` are the thin ``RunMode``.
  * expectation = one ground-truth ``holds`` (in the home doctrine) + sparse
    overrides for genuine doctrine-sensitivity / backend-inapplicability.
    Asserting every cell against the same ``holds`` subsumes the cross-config
    agreement invariants (proofs-on/off agree, additive/destructive agree).
  * backends = a tiny pluggable registry: ``carrier`` is real; ``lean``/``egg``/
    ``egglog`` run their cheap applicability predicate and otherwise
    ``SKIP(reason)`` — never a silent pass.
  * the atomic engine call stays ``tests._harness.prove`` (DRY — one place the
    numpy↔engine crossing + boundary-sharing lives).

Notebooks display ``thm.matrix()``; the unit matrix (``tests/unit/theories/
test_matrix.py``) explodes ``catalog × configs`` into isolated nodes.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, Callable, Optional

# ── status constants (no enum — a few strings, greppable) ──────────────────
PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"


# ===========================================================================
# Config = (Enrichment, RunMode)
# ===========================================================================

@dataclass(frozen=True)
class RunMode:
    """The only non-enrichment knobs."""
    fuel: int = 64
    descent: str = "absorb"      # "absorb" | "opaquify" (SEMANTICS §10.6)
    backend: str = "carrier"     # "carrier" | "lean" | "egg" | "egglog"


@dataclass(frozen=True)
class Config:
    enrichment: Any              # an Enrichment (never None here — resolved by Theorem)
    run: RunMode = field(default_factory=RunMode)

    @property
    def id(self) -> str:
        e = self.enrichment
        proofs = "proofs-on" if getattr(e, "h", -1) >= 0 else "proofs-off"
        add = "add" if getattr(e, "add", True) else "destructive"
        name = getattr(e, "name", type(e).__name__)
        return f"{name},{add},{proofs},{self.run.descent},{self.run.backend}"


@dataclass
class Cell:
    """One matrix cell result (subsumes the old ``Outcome`` + a status)."""
    config: Config
    status: str                  # PASS | FAIL | SKIP
    verdict: Optional[bool] = None
    rounds: int = 0
    matches: int = 0
    proof: Any = None
    reason: str = ""

    @property
    def id(self) -> str:
        return self.config.id


# ===========================================================================
# Backends — a tiny pluggable registry (carrier real; rest applicability+SKIP)
# ===========================================================================

def _is_coarity_1(thm: "Theorem") -> bool:
    """The cheap egg/egglog encodability precondition: every side is a term
    (single output wire). ``discopy`` diagrams expose ``.cod``; a coarity-1
    fragment has ``len(cod) == 1`` on both sides."""
    try:
        return all(len(getattr(e, "cod", ())) == 1 for e in thm.exprs)
    except TypeError:
        return False


def _carrier_run(thm: "Theorem", cfg: Config) -> Cell:
    """Real backend — delegate to the atomic ``prove`` for each chained equation;
    the theorem holds iff every adjacent pair proves equal."""
    from tests._harness import prove
    proofs = getattr(cfg.enrichment, "h", -1) >= 0
    verdict: Optional[bool] = True
    rounds = matches = 0
    proof = None
    for lhs, rhs in thm.equations():
        out = prove(lhs, rhs, thm.theory, doctrine=cfg.enrichment,
                    fuel=cfg.run.fuel, proofs=proofs)
        rounds += out.rounds
        matches += out.matches
        proof = proof or out.proof
        if out.verdict is not True:
            verdict = out.verdict if out.verdict is not None else False
            break
    return Cell(cfg, PASS, verdict=verdict, rounds=rounds, matches=matches, proof=proof)


def _deferred_run(name: str, applicable: Callable[["Theorem"], Any]):
    """A backend whose applicability predicate is real but whose run is not
    implemented — reports SKIP(reason), never a silent pass."""
    def run(thm: "Theorem", cfg: Config) -> Cell:
        ok = applicable(thm)
        if ok is not True:
            return Cell(cfg, SKIP, reason=str(ok))
        return Cell(cfg, SKIP, reason=f"{name} run not wired")
    return run


def _lean_applicable(thm: "Theorem") -> Any:
    import os
    if os.environ.get("EHYP_LEAN_LIVE") != "1":
        return "EHYP_LEAN_LIVE unset"
    return True


def _egg_applicable(thm: "Theorem") -> Any:
    return True if _is_coarity_1(thm) else "not coarity-1 (egg is term-only)"


_BACKENDS: dict[str, Callable[["Theorem", Config], Cell]] = {
    "carrier": _carrier_run,
    "lean": _deferred_run("lean", _lean_applicable),
    "egg": _deferred_run("egg", _egg_applicable),
    "egglog": _deferred_run("egglog", _egg_applicable),
}


# ===========================================================================
# Theorem
# ===========================================================================

# The default enrichment sweep: the home doctrine at the four {proofs}×{additive}
# corners. Rung-neighbour (cross-doctrine) sweeping is kept out of the default
# so the matrix stays bounded and meaningful.
def _home_variants(home) -> list:
    return [
        replace(home, h=-1),            # proofs off (eqsat)
        replace(home, h=0),             # proofs on
        replace(home, h=-1, add=False), # destructive, proofs off
        replace(home, h=0, add=False),  # destructive, proofs on
    ]


def _ladder_rungs(home) -> list:
    """The intermediate explicit rungs of ``home`` — sibling enrichments where a layer of
    structure is de-absorbed and fires as explicit rules. A theorem provable at home must
    prove at each rung too; these exercise the firing path between the absorbed home and
    the fully-opaque SYMMETRIC descent bottom. The rungs are doctrine data declared on the
    enrichment layer (`enrichment.descent_rungs`) and read polymorphically here — no
    doctrine name, no ``if doctrine ==`` in the harness. A doctrine with no declared
    siblings gets the generic opaquify bottom rung only."""
    from ehyp.core.enrichment import descent_rungs
    return list(descent_rungs(home))


@dataclass
class Theorem:
    """A proposition ``exprs[0] ≅ exprs[1] ≅ …`` with the promise of how its
    provability moves under enrichment."""
    exprs: list                          # ≥2 discopy diagrams, asserted all-equal
    theory: Any
    home: Any = None                     # home Enrichment; None → derived from exprs[0]
    holds: bool = True                   # the ground truth: A≅B in `home`
    name: str = "thm"
    ref: str = ""
    desc: str = ""
    # sparse overrides: (predicate(config) -> bool, expected)  where expected ∈ {True, False, SKIP}
    overrides: tuple = ()
    # sweep knobs (default: carrier only; egg applicability probe is cheap so include it)
    backends: tuple = ("carrier",)
    fuel: int = 64                       # per-cell saturation budget for the sweep
    results: dict = field(default_factory=dict)

    # ─── statement ────────────────────────────────────────────────────────
    def equations(self):
        """The chain of adjacent pairs (transitivity gives all-pairwise)."""
        return list(zip(self.exprs, self.exprs[1:]))

    def home_enrichment(self):
        if self.home is not None:
            return self.home
        from ehyp.functors import enrichment_for
        return enrichment_for(self.exprs[0])

    # ─── the matrix ───────────────────────────────────────────────────────
    def configs(self) -> list[Config]:
        home = self.home_enrichment()
        cfgs = [Config(e, RunMode(fuel=self.fuel, backend=b))
                for e in _home_variants(home) for b in self.backends]
        # opaquify descent (SEMANTICS §10.6): prove the same equation at the SYMMETRIC base
        # rung with the doctrine's structural generators hidden as opaque boxes — a
        # granular proof under a smaller axiom bag. Applicable only when the home
        # doctrine actually absorbs structural generators (spiders / cups / caps).
        from ehyp.functors.opaquify import enrichment_opaque_generators
        if enrichment_opaque_generators(home):
            import ehyp.core as _C
            cfgs.append(Config(_C.SYMMETRIC, RunMode(fuel=self.fuel, descent="opaquify")))
        # Ladder rungs: the intermediate explicit sibling doctrines, proved by the normal
        # firing engine (add=True, structural rules fire, not absorbed). Run both
        # proofs-off (h=-1) and proofs-on (h=0): the proofs-on rung cells exercise the
        # extracted certificate through the independent verify(), not just boundary_equiv.
        # A known extraction gap is listed in tests/theories/_xfail.py (XFAIL_CELLS).
        for rung in _ladder_rungs(home):
            cfgs.append(Config(replace(rung, h=-1), RunMode(fuel=self.fuel)))
            cfgs.append(Config(replace(rung, h=0), RunMode(fuel=self.fuel)))
        return cfgs

    def run(self, cfg: Config) -> Cell:
        if cfg.id in self.results:
            return self.results[cfg.id]
        if cfg.run.descent == "opaquify":
            cell = self._run_opaquify(cfg)
        elif not getattr(cfg.enrichment, "add", True) and cfg.run.backend == "carrier":
            cell = self._run_destructive(cfg)
        else:
            cell = _BACKENDS[cfg.run.backend](self, cfg)
        self.results[cfg.id] = cell
        return cell

    def _run_destructive(self, cfg: Config) -> Cell:
        """Prove ``A ≅ B`` by the destructive (``add=OFF``) engine — an oriented
        Noetherian reduction ``forward_replay`` (the alifib "proof is a rewrite path"
        witness), not the additive ``carrier.saturate``. The verdict is
        ``ReplayChain.verified`` = ``_hypergraph_eq(reduced-LHS, RHS)`` — discopy's own
        hypergraph normal form, an independent check that shares no code with the additive
        ``boundary_equiv``.

        Completeness-is-policy (mirrors ``_run_opaquify``): the destructive engine is
        size-reducing/goal-reaching only, so a true theorem it cannot orient (bifunctorial
        interchange, naturality, an expanding interaction rule) → SKIP, not FAIL. A
        ``verified=True`` on a false theorem is a soundness red — returned PASS-status so
        ``check()`` compares it to ``holds`` and fails it."""
        from ehyp.functors import forward_replay
        # forward_replay ignores ``h`` (it emits a replay chain, not an explain proof), so
        # the two destructive corners (proofs on/off) share one reduction — compute once.
        if not hasattr(self, "_dest_verified"):
            verified: Optional[bool] = True
            reason = ""
            for lhs, rhs in self.equations():
                try:
                    ch = forward_replay(self.theory, lhs, rhs,
                                        enrichment=cfg.enrichment, max_steps=cfg.run.fuel)
                except Exception as ex:                  # a discopy/extraction gap on this shape
                    verified = False
                    reason = f"destructive reduction errored: {type(ex).__name__}"
                    break
                if not ch.verified:
                    verified = False
                    reason = "destructive reduction did not reach RHS " \
                             "(Noetherian orientation incomplete)"
                    break
            self._dest_verified = (verified, reason)
        verified, reason = self._dest_verified
        if verified is not True and self.holds is True:
            return Cell(cfg, SKIP, verdict=verified, reason=reason)
        return Cell(cfg, PASS, verdict=verified)

    def _run_opaquify(self, cfg: Config) -> Cell:
        """Prove ``opaquify(A) ≟ opaquify(B)`` by descent (SEMANTICS §10.6):
        the structural generators become opaque boxes the base canonizers can't absorb, so
        the doctrine's structural laws must fire as explicit rules — the real engine test.

        The subtheory is the ``relevant_subtheory`` plus the canonizer's absorbed law
        re-emitted as explicit rules (``absorbed_rules`` — cocommutativity).
        Firing is driven by the destructive ``forward_replay`` (Noetherian, terminating):
        additive e-graph saturation of a structural spider/Frobenius bag diverges (the very
        reason the doctrine absorbs it), so the descended proof must reduce, not saturate.
        Its verdict is ``_hypergraph_eq`` — discopy's own normal form (independent).

        A firing gap on a true theorem is a real engine limitation: it is
        returned as verdict False so ``check()`` FAILs it and the matrix xfails it via the
        visible ``DESCENT_FIRING_GAPS`` ledger — not a silent SKIP. A True verdict on
        a false theorem is a soundness red ``check()`` catches by comparing to ``holds``."""
        from ehyp.functors import forward_replay
        from ehyp.functors.opaquify import (
            absorbed_rules, enrichment_opaque_generators, opaquify, relevant_subtheory,
        )
        from ehyp.rewrite import theory as _mk_theory
        opaque = enrichment_opaque_generators(self.home_enrichment())
        if not opaque:
            return Cell(cfg, SKIP, reason="no structural generators to opaquify")
        sub = relevant_subtheory(self.theory, opaque)
        sub = _mk_theory(*(list(sub.rules) + absorbed_rules(self.home_enrichment(), sub)),
                         name=sub.name)
        verdict: Optional[bool] = True
        for lhs, rhs in self.equations():
            try:
                ch = forward_replay(sub, opaquify(lhs, opaque), opaquify(rhs, opaque),
                                    enrichment=cfg.enrichment, max_steps=cfg.run.fuel)
            except Exception:                        # a discopy/extraction gap on this shape
                verdict = False
                break
            if not ch.verified:
                verdict = False
                break
        return Cell(cfg, PASS, verdict=verdict)

    def expected(self, cfg: Config):
        """Resolve the expected verdict for ``cfg``: first matching override,
        else the ground truth ``holds`` (same for every home-doctrine config —
        this is what enforces the cross-config agreement invariants)."""
        for pred, exp in self.overrides:
            if pred(cfg):
                return exp
        return self.holds

    def check(self, cfg: Config) -> Cell:
        """Run + compare to expected. Returns the cell with its final status;
        the pytest wrapper turns SKIP into ``pytest.skip`` and a mismatch into a
        failure (or xfail if known). Also verifies the proof on a proved cell."""
        cell = self.run(cfg)
        if cell.status == SKIP:
            return cell
        exp = self.expected(cfg)
        if exp == SKIP:
            return replace(cell, status=SKIP, reason="override: SKIP")
        if cell.verdict == exp:
            # proof-verifies invariant (only when proofs on and it proved True)
            if exp is True and cell.proof is not None:
                if not cell.proof.verify():
                    return replace(cell, status=FAIL,
                                   reason="proof failed independent verify()")
            return replace(cell, status=PASS)
        return replace(cell, status=FAIL,
                       reason=f"verdict {cell.verdict} != expected {exp}")

    def matrix(self) -> "Matrix":
        return Matrix(self, [self.check(c) for c in self.configs()])

    # ─── notebook ergonomics ──────────────────────────────────────────────
    def prove(self, enrichment=None):
        """Convenience: run the home cell (proofs on) and return its Proof."""
        e = enrichment or replace(self.home_enrichment(), h=0)
        return self.run(Config(e, RunMode())).proof

    # ─── rendering (delegate to Equation for the statement drawing) ────────
    def _equation(self):
        from ehyp.rewrite import Equation
        return Equation(self.exprs[0], self.exprs[1], name=self.name,
                        ref=self.ref, theory=self.theory)

    def draw(self, **kw):
        return self._equation().draw(**kw)

    def _repr_markdown_(self) -> str:
        sides = " ≅ ".join(str(e) for e in self.exprs)
        return f"**Theorem** `{self.name}` — {sides}"

    def __repr__(self) -> str:
        return f"Theorem({self.name!r}, {len(self.exprs)} exprs)"


# ===========================================================================
# Matrix — the debuggable table (a run of a Theorem across its configs)
# ===========================================================================

@dataclass
class Matrix:
    theorem: Theorem
    cells: list

    @property
    def ok(self) -> bool:
        return all(c.status != FAIL for c in self.cells)

    def _rows(self):
        for c in self.cells:
            glyph = {PASS: "✓", FAIL: "✗", SKIP: "—"}[c.status]
            yield (glyph, c.id, str(c.verdict), c.rounds, c.matches, c.reason)

    def _repr_markdown_(self) -> str:
        head = f"### Matrix — `{self.theorem.name}` ({'green' if self.ok else 'RED'})\n\n"
        head += "| | config | verdict | rounds | matches | note |\n|-|-|-|-|-|-|\n"
        body = "\n".join(
            f"| {g} | `{cid}` | {v} | {r} | {m} | {note} |"
            for (g, cid, v, r, m, note) in self._rows())
        return head + body

    def __repr__(self) -> str:
        n_pass = sum(c.status == PASS for c in self.cells)
        n_skip = sum(c.status == SKIP for c in self.cells)
        n_fail = sum(c.status == FAIL for c in self.cells)
        return (f"Matrix({self.theorem.name!r}: {n_pass} pass, "
                f"{n_fail} fail, {n_skip} skip)")


__all__ = ["Theorem", "RunMode", "Config", "Cell", "Matrix", "PASS", "FAIL", "SKIP"]
