"""Unit tests for ``Enrichment``."""
from __future__ import annotations

from ehyp.core import (
    BRAIDED,
    CARTESIAN,
    COMPACT_CLOSED,
    FROBENIUS,
    MARKOV,
    MONOIDAL,
    PIVOTAL,
    RIBBON,
    RIGID,
    SYMMETRIC,
    ZX,
    Enrichment,
    Supply,
    TRIVIAL,
    Z2,
    Tier,
    derive_tier,
)


class TestTierDerivation:
    def test_monoidal_is_safe(self):
        assert derive_tier(MONOIDAL) is Tier.SAFE

    def test_cartesian_is_safe(self):
        assert derive_tier(CARTESIAN) is Tier.SAFE

    def test_symmetric_is_amber(self):
        assert derive_tier(SYMMETRIC) is Tier.AMBER

    def test_compact_closed_is_amber(self):
        assert derive_tier(COMPACT_CLOSED) is Tier.AMBER

    def test_rigid_pivotal_are_amber(self):
        # Duals + snakes, no braid ⇒ AMBER (planar PTIME).
        assert derive_tier(RIGID) is Tier.AMBER
        assert derive_tier(PIVOTAL) is Tier.AMBER

    def test_ribbon_is_out(self):
        # Ribbon = braided + twist ⇒ OUT (the braid/twist are genuine cells);
        # only the planar snake fragment is absorbed.
        assert derive_tier(RIBBON) is Tier.OUT

    def test_frobenius_is_red(self):
        assert derive_tier(FROBENIUS) is Tier.RED

    def test_braided_is_out(self):
        assert derive_tier(BRAIDED) is Tier.OUT

    def test_zx_is_red_via_spider_fusion_connectivity(self):
        """ZX is RED: it has a `SpiderFusion` canonizer, i.e. full spider
        (unrestricted, hypergraph) connectivity — the same as FROBENIUS. The tier
        is read off the CONNECTIVITY (the canonizer set + G + swap absorption), not a
        stringly tag; ZX used to mis-derive SAFE, which wrongly omitted the convex filter."""
        assert derive_tier(ZX) is Tier.RED
        # A monogamous doctrine with no spider fusion stays below RED.
        monogamous = ZX.__class__(ZX.G, h=ZX.h, Q_uf=ZX.Q_uf, W=Supply())
        assert derive_tier(monogamous) is not Tier.RED



class TestDoctrineDataclass:
    def test_frozen(self):
        import pytest
        with pytest.raises(Exception):
            MONOIDAL.h = 5     # type: ignore[misc]

    def test_hashable(self):
        # frozen dataclass with hashable fields = hashable
        assert hash(MONOIDAL) is not None
        assert hash(FROBENIUS) is not None

    def test_equality(self):
        assert MONOIDAL == Enrichment(TRIVIAL)
        # SYMMETRIC absorbs swaps (frame permutation) AND trace (feedback loop)
        # at lowering, so equality requires both flags too.
        assert SYMMETRIC == Enrichment(
            Z2, W=Supply(symmetric=True, trace=True),
        )
        assert FROBENIUS != Enrichment(Z2)        # different canonizers


class TestCartesianCollapseFlags:
    """The copy/discard absorption split (Fox `[fox-1976]` vs affine Markov
    `[cho-jacobs-2019]`)."""

    def test_cartesian_absorbs_both(self):
        # Cartesian: copy AND discard natural ⇒ both absorbed at lowering.
        assert CARTESIAN.absorb_copy is True
        assert CARTESIAN.absorb_discard is True

    def test_markov_absorbs_discard_only(self):
        # Markov/semicartesian: discard natural, copy NOT (deterministic ≠
        # stochastic). Absorbing copy would wrongly prove copy_nat — the split
        # is a SOUNDNESS requirement.
        assert MARKOV.absorb_discard is True
        assert MARKOV.absorb_copy is False

    def test_monoidal_absorbs_neither(self):
        assert MONOIDAL.absorb_copy is False
        assert MONOIDAL.absorb_discard is False

    def test_cartesian_and_markov_stay_safe(self):
        # Adding copy/discard absorption does not change the tier (no
        # spider/snake/swap in `absorb`; G trivial).
        assert derive_tier(CARTESIAN) is Tier.SAFE
        assert derive_tier(MARKOV) is Tier.SAFE


class TestSwapAbsorptionLattice:
    """`absorb_swaps` must be set EXACTLY on the symmetric-or-finer doctrines.

    A symmetric monoidal category has σ²=id, so swaps absorb at lowering (a pure
    frame permutation — `diagram_carrier.lower:264`). The failure mode of a
    MISSING flag is invisible: a theorem like `Δ;σ=Δ` just quietly proves False
    (the swap is interned as a genuine cell). This lattice test guards against
    that silent regression (e.g. omitting the flag on CARTESIAN / MARKOV / ZX).
    """

    def test_symmetric_or_finer_absorb_swaps(self):
        # Symmetric monoidal (or richer with σ²=id): swaps MUST absorb.
        for e in (SYMMETRIC, CARTESIAN, MARKOV, COMPACT_CLOSED, FROBENIUS, ZX):
            assert e.absorb_swaps is True, f"{e!r} is symmetric — must absorb swaps"

    def test_planar_or_braided_do_not_absorb_swaps(self):
        # MONOIDAL = planar (no swap). RIGID/PIVOTAL = planar autonomous (duals,
        # NOT symmetric). BRAIDED/RIBBON = σ²≠id, the braid is a genuine cell.
        for e in (MONOIDAL, RIGID, PIVOTAL, BRAIDED, RIBBON):
            assert e.absorb_swaps is False, (
                f"{e!r} is planar/braided — swaps must NOT absorb (σ²≠id or no swap)"
            )


class TestGroupObjects:
    """The ``G``/``Q_uf`` coordinates are group objects, not an enum: each
    subclass carries real ``identity``/``compose``/``inverse`` + self-describing properties."""

    def test_group_algebra(self):
        from ehyp.core import TRIVIAL, Z, Z2, BRAID
        # ℤ/2 (the sign group): XOR compose, self-inverse, numba xor-fold.
        assert Z2.identity == 0
        assert Z2.compose(1, 1) == 0 and Z2.compose(1, 0) == 1
        assert Z2.inverse(1) == 1
        assert Z2.numba_fold == "xor" and Z2.is_trivial is False
        # ℤ (a value weight): additive.
        assert Z.compose(3, 4) == 7 and Z.inverse(3) == -3 and Z.numba_fold == "add"
        # Trivial: everything is the identity; numba-foldable.
        assert TRIVIAL.is_trivial is True and TRIVIAL.compose(5, 7) == 0
        # Braid: OUT tier; the fast column carries only its ℤ/2 crossing-parity abelianization
        # (the true non-abelian group needs the GeneralUF).
        assert BRAID.tier == "OUT" and BRAID.numba_fold == "xor"
        assert BRAID.compose((1,), (1,)) == (1, 1)     # the true op is word concat (non-abelian)

    def test_build_group_is_generic(self):
        # A ready group IS its own value group; a PhaseGroupSpec builds its codec — both via
        # the SAME ``build_group()`` call (no isinstance switch at the callsite).
        from ehyp.core import Z
        from ehyp.core._valuegroup import PhaseCodec, PhaseGroupSpec
        assert Z.build_group() is Z
        assert isinstance(PhaseGroupSpec().build_group(), PhaseCodec)

    def test_tier_values(self):
        assert {t.name for t in Tier} == {"SAFE", "AMBER", "RED", "OUT"}
