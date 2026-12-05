"""
``ehyp.core.enrichment`` — the 5-coordinate ``Enrichment`` dataclass.

# Categorical target: the (W, G, h, Q_UF, add) enrichment.
# Per SEMANTICS.md §1: every named equality-reasoning engine is one point in
# (G, h, Q_UF, add). The dynamic ICO branches only on E.
#
# ``G`` is the engine UF-edge orientation group ``G_edge`` (SEMANTICS §2.0), distinct from
# the type-theoretic polarity of Twisted Type Theory `[ttt]` (§1). A Twist operator bridging
# the two is conjectural; the matcher does not support it.
#
# Instance per quadrant:
#   Q1 (default, our engine):  (trivial, -1, {1}, {*}, ON)
#   Q2 (open spec target):     (Z/2,    -1, {1}, {*}, ON)
#   Q3 (λ / MLTT):             (trivial, -1, {1}, {*}, OFF)
#   Q4 (alifib / KB):          (Z/2,    -1, {1}, {*}, OFF)
#
# See SEMANTICS.md §1 and §2.2 (quadrants), §2.0 (coordinate table).

Roles (SEMANTICS §14.1):
  - program: selects the matcher/canonizer configuration per theory.
  - datum:   the dataclass instance; small, hashable, embedded inline in theory cell rows.
  - proof:   the derived tier classification; ``assert_quadrant`` is the audit gate.
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, replace as _replace
from functools import lru_cache

from ehyp.core._canonizer import (  # noqa: F401
    Canonizer,
    PiCommute,
    SnakeYank,
    SpiderFusion,
)
from ehyp.core._valuegroup import (
    BRAID,
    TRIVIAL,
    Z,
    Z2,
    Group,
    PhaseGroupSpec,
)

# ``G`` / ``Q_uf`` are group objects (``ehyp.core._valuegroup``), not an enum: a callsite reads
# the group's own methods/properties (``compose``/``inverse``/``is_trivial``/``tier``/
# ``numba_fold``) and the concrete subclass specialises. ``TRIVIAL``/``Z2``/``Z``/``BRAID`` are
# the singletons.


class Tier(enum.Enum):
    """SEMANTICS.md §4 tier ladder. Classification only — not stored on
    Enrichment. Used by ``derive_tier`` for inspection."""

    SAFE = "safe"
    AMBER = "amber"
    RED = "red"
    OUT = "out"


class Quadrant(enum.Enum):
    """The four engine quadrants per SEMANTICS.md §1 (the 2×2 carve on `(G, add)`).

    Recovered via the quadrant table (SEMANTICS §2.2) — read `(G, add)` only.
    `h`, `Q_uf` are orthogonal to the quadrant carve."""

    Q1 = "Q1"  # add=ON,  G=trivial: HoTT-flavoured eqsat (egg / egglog corner; our default)
    Q2 = "Q2"  # add=ON,  G≠trivial: DTT-flavoured eqsat (open spec target; no engine yet)
    Q3 = "Q3"  # add=OFF, G=trivial: symmetric β-reduction (λ-calculus / MLTT corner)
    Q4 = "Q4"  # add=OFF, G≠trivial: directed reduction (alifib / classical Knuth-Bendix)


@dataclass(frozen=True)
class Supply:
    """``W`` — the PROP presentation's supplied algebraic structure (`[fong-spivak]` supply;
    `[carboni-walters]`). The single source the operational absorption flags derive from:
    a doctrine names *what* it supplies; the engine computes how each law is realised
    (lowering-absorb / canonizer / sign-fold). All fields are data (colour sets are tuples,
    not hardcoded). Frozen + hashable so ``Enrichment`` stays embeddable in cell rows.

    These derivations reproduce every one of the 13 doctrines' former hand-set flags
    exactly."""

    symmetric: bool = False        # σ²=id (a symmetric monoidal supply)
    comonoid: str = ""             # "" | "affine" (discard natural) | "cartesian" (copy+discard natural)
    frobenius: tuple = ()          # special-Frobenius spider operators / colours that FUSE
    duals: bool = False            # cups/caps (compact/rigid/pivotal snakes)
    braided: bool = False          # σ²≠id (braided/ribbon — OUT tier)
    trace: bool = False            # a symmetric feedback trace
    involutions: tuple = ()        # g²=id ops absorbed as a ℤ/2 sign-fold (ZX Hadamard)
    absorb_pi_commute: bool = False  # ZX degenerate state/effect π-commute (the `PiCommute` canonizer)
    colours_on_sign: tuple = ()    # colour ordering whose index IS the G=ℤ/2 sign parity —
                                   # when set, the spider op is colourless ("spider",) and colour
                                   # rides the UF sign (X = Z conjugated by H; H IS the σ=1 edge).
                                   # colours_on_sign[0] is the σ=0 reference colour. Empty ⇒ colour
                                   # lives in the op key (op-colour doctrines).

    # ── derivations: the former Enrichment flags, computed from the supply ──
    @property
    def absorb_swaps(self) -> bool:
        return self.symmetric

    @property
    def absorb_copy(self) -> bool:
        return self.comonoid == "cartesian"          # copy natural ⇒ frame fork (Fox)

    @property
    def absorb_discard(self) -> bool:
        return self.comonoid in ("affine", "cartesian")

    @property
    def hashcons(self) -> bool:
        return self.comonoid != "affine"             # affine/markov = stochastic ⇒ determinism OFF

    @property
    def absorb_trace(self) -> bool:
        return self.trace

    @property
    def absorb_snakes(self) -> bool:
        return self.duals and self.braided           # planar snake absorbed at lowering under a braid

    @property
    def involution_ops(self) -> tuple:
        return self.involutions

    @property
    def canonizers(self) -> tuple:
        # Cached on the frozen+hashable Supply value: the rungs are read on the
        # ``saturate`` hot path via ``enrichment.canonizers``; rebuilding the frozen rung
        # objects every access was pure allocation. Doctrines are singletons, so the cache
        # is a handful of entries. The rungs are themselves frozen ⇒ safe to share.
        return _canonizers_for(self)


# The discopy ``frobenius.Spider`` TYPE name — the canonical Frobenius spider box KIND. A
# colour-on-σ doctrine's diagrams carry its colours (``Z``/``X``) AND this generic spider
# (its catalog mixes ``zx.Z``/``zx.X`` with ``fr.Spider`` from the inherited frobenius
# axioms), so ``opaquify`` must match both. Named here so it is not a bare literal.
_FROBENIUS_SPIDER_KIND = "Spider"


@lru_cache(maxsize=None)
def _canonizers_for(supply: "Supply") -> tuple:
    """The absorption ladder for ``supply`` — built once per distinct supply value.
    Reads only the supply's data (which operators fuse / snake / π-commute); no doctrine
    name, no enum — a new rung plugs in by a new supply predicate here."""
    cs: list = []
    if supply.frobenius:
        # ``opaquify`` matches discopy box kinds (SEMANTICS §10.6). The op-colour
        # model names its spiders by operator (Frobenius ``Spider``); the colour-on-σ model
        # carries them as colour boxes plus the generic Frobenius spider — so its opaque kinds
        # are ``colours_on_sign`` ∪ {the Frobenius-spider kind}, and the op-colour model's are
        # its operators (already the discopy kinds).
        box_kinds = ((tuple(supply.colours_on_sign) + (_FROBENIUS_SPIDER_KIND,))
                     if supply.colours_on_sign else supply.frobenius)
        cs.append(SpiderFusion(operators=supply.frobenius, box_kinds=box_kinds))
    if supply.absorb_pi_commute:
        cs.append(PiCommute(pair=tuple(supply.frobenius[:2])))
    if supply.duals and not supply.braided:          # snake as a canonizer (compact/rigid/pivotal)
        cs.append(SnakeYank(colours=supply.frobenius) if supply.frobenius else SnakeYank())
    return tuple(cs)


@dataclass(frozen=True)
class Enrichment:
    """The ``E = (W, G, Q_UF, h, add)`` enrichment. ``W`` (the supplied structure) is the
    single source from which the operational absorption flags derive —
    ``absorb_swaps``/``absorb_copy``/``absorb_discard``/``hashcons``/``absorb_snakes``/
    ``absorb_trace``/``involution_ops``/``canonizers`` are all properties reading ``self.W``
    (SEMANTICS.md §1, §2.2).

    [DEF] flat dataclass, no packing. The matcher reads fields directly when it
    builds a theory's matcher (one-shot per theory; cost negligible).

    Expected to change as absorption effects are measured, canonizers are added and new
    doctrines are integrated. Keep fields readable; resist packing/optimization until
    benchmarks demand it.
    """

    G: Group
    """The engine-level orientation group ``G_edge`` per SEMANTICS.md §2.0 (the ``σ`` column on
    UF edges) — a :class:`Group` object (``TRIVIAL``/``Z2``/``BRAID``), whose ``compose``/``inverse``
    the UF folds. Must be a group (path-compression folds need inverses, SEMANTICS §3.5)."""

    h: int = -1
    """Truncation level. ``-1`` = truncate (eqsat); ``≥0`` = keep proof depth
    (proof-producing)."""

    Q_uf: Group = TRIVIAL
    """The UF's value group ``v`` (SEMANTICS.md §2.0) — a :class:`Group` object (or a hashable
    :class:`PhaseGroupSpec` descriptor with ``build_group()``). Must be a group (invertibility
    required for path-compression fold, SEMANTICS §3.5)."""

    add: bool = True
    """The operational coordinate of the enrichment (SEMANTICS.md §1, §2.0).

    True  = additive (Q1 / Q2): WRITE colim-per-match, ⊥-row join, lfp Kleene.
    False = destructive (Q3 / Q4): in-place replace, Noetherian normal form.

    Defaults to True (Q1 corner). Destructive WRITE is implemented — the interpreted
    ``TheoryMatcher.rewrite_once`` (delete the redex, glue the derived RHS, in place) driven
    by ``functors.proof_replay.saturate_destructive`` / ``forward_replay`` (plain python +
    numba, the same interpreted matcher as additive). The categorical universal property of
    destructive WRITE (SEMANTICS §6.3, §10.1) is open — a theory-side confluence question."""

    W: Supply = Supply()
    """``W`` — the supplied structure. The absorption flags below derive from it, so a
    doctrine is fully specified by ``(W, G, Q_uf, h, add)`` and nothing is hand-set twice."""

    # ── derived absorption policy — a deliberate flat facade over ``self.W`` so a caller
    #    reads ``e.absorb_swaps`` (the doctrine's operational policy) without knowing the
    #    flags are derived in ``Supply``; ``W`` is the single source. Kept as a facade:
    #    the alternative (callers reach ``e.W.x``) leaks the supply layout everywhere. ──
    @property
    def absorb_swaps(self) -> bool: return self.W.absorb_swaps
    @property
    def absorb_copy(self) -> bool: return self.W.absorb_copy
    @property
    def absorb_discard(self) -> bool: return self.W.absorb_discard
    @property
    def hashcons(self) -> bool: return self.W.hashcons
    @property
    def absorb_snakes(self) -> bool: return self.W.absorb_snakes
    @property
    def absorb_trace(self) -> bool: return self.W.absorb_trace
    @property
    def involution_ops(self) -> tuple: return self.W.involution_ops
    @property
    def canonizers(self) -> tuple: return self.W.canonizers
    @property
    def colours_on_sign(self) -> tuple: return self.W.colours_on_sign

    # ─── identity + repr (the doctrine a human selects) ────────────────────
    @property
    def name(self) -> str:
        """The doctrine's preset name (``FROBENIUS``, ``ZX``, …) when this IS a
        preset, else a compact structural summary. What a human calls the doctrine
        — so callers stop deriving it from module strings."""
        # Normalise ``h`` (proofs on/off) out of the key — it's orthogonal to the
        # doctrine's identity, and ``Carrier`` flips it via ``_replace`` for the
        # ``proofs=`` convenience.
        preset = _PRESET_NAMES.get(_replace(self, h=-1))
        if preset is not None:
            return preset
        g = getattr(self.G, "name", None) or type(self.G).__name__
        return f"⟨G={g}, {'additive' if self.add else 'destructive'}⟩"

    def __repr__(self) -> str:
        proofs = "on" if self.h >= 0 else "off"
        return f"Enrichment[{self.name}] (proofs {proofs})"


# The tier ladder as a join-semilattice (SEMANTICS.md §4). Each structural contributor
# reports its own ``.tier`` (the group, each canonizer); ``derive_tier`` folds ``max``. No
# ``type(c).__name__`` string set, no ``is BRAID``.
_TIER_RANK = {"SAFE": 0, "AMBER": 1, "RED": 2, "OUT": 3}


def derive_tier(e: Enrichment) -> Tier:
    """The SEMANTICS tier (§4 ladder) = the join of every structural contributor's own tier:
    the group ``G`` (``ℤ/2 → AMBER`` signed swap, ``Braid → OUT``) and each canonizer
    (``SpiderFusion → RED``, ``SnakeYank → AMBER``, ``PiCommute → RED``). Pure; not stored. Each
    object self-reports ``.tier`` and we ``max`` — no enum/class-name match, no special case (a
    trivial-sign cartesian is SAFE, a ℤ/2 symmetric is AMBER, purely from ``G.tier``)."""
    contributions = [e.G.tier] + [c.tier for c in e.canonizers]
    return Tier[max(contributions, key=_TIER_RANK.__getitem__)]


def quadrant_of(e: Enrichment) -> Quadrant:
    """SEMANTICS.md §1 quadrant table: read ``(G, add)`` only. The other three
    enrichment coordinates (`h`, `Q_uf`) are orthogonal to the carve.

    Q1 = additive + G_trivial  (egg / egglog / our default)
    Q2 = additive + G≠trivial  (open spec target)
    Q3 = destructive + G_trivial  (λ-calculus / MLTT)
    Q4 = destructive + G≠trivial  (alifib / classical Knuth-Bendix)
    """
    g_trivial = e.G.is_trivial            # the group SELF-REPORTS triviality (not ``is TRIVIAL``)
    if e.add and g_trivial:
        return Quadrant.Q1
    if e.add and not g_trivial:
        return Quadrant.Q2
    if (not e.add) and g_trivial:
        return Quadrant.Q3
    return Quadrant.Q4


def assert_quadrant(e: Enrichment, expected: Quadrant) -> None:
    """Audit gate: raise if the doctrine's quadrant doesn't match (SEMANTICS.md §2.2).

    Intended for use in ``tests/`` per-doctrine fixtures.
    Every named preset is Q1 or Q2 (add=True); the Q3/Q4 destructive corner runs the
    interpreted ``saturate_destructive`` / ``forward_replay`` reducer (no preset defaults to
    it, but ``replace(e, add=False)`` selects it — see the Theorem matrix's destructive cells).
    """
    actual = quadrant_of(e)
    if actual is not expected:
        raise AssertionError(
            f"doctrine quadrant mismatch: expected {expected.value}, got {actual.value} "
            f"(G={type(e.G).__name__}, add={e.add})"
        )


# ─── Per-doctrine instance constants ────────────────────────────────────────

# [DEF] Each constant is the absorbed-mode default; explicit mode = the
# same Enrichment (canonizers cleared). All named presets sit at Q1 or Q2 (add=True);
# the Q3/Q4 destructive corner is reached via ``replace(e, add=False)`` and runs the
# interpreted ``saturate_destructive`` reducer (no dedicated preset).

MONOIDAL = Enrichment(TRIVIAL, add=True)
"""``[selinger]`` planar monoidal. No enrichment. Q1."""

SYMMETRIC = Enrichment(
    Z2, add=True, W=Supply(symmetric=True, trace=True),
)
"""Symmetric monoidal (+ trace). Swaps absorbed at lowering (frame permutation)
⇒ swap_invol + swap_nat by construction; trace absorbed as a feedback loop ⇒
yanking + vanishing by construction (symmetric trace = plain feedback, no
twist). Q2/AMBER."""

CARTESIAN = Enrichment(
    TRIVIAL, add=True, W=Supply(symmetric=True, comonoid="cartesian"),
)
"""``[fox-1976]`` Cartesian. A cartesian category IS symmetric monoidal (the
canonical product symmetry, σ²=id), so swaps are absorbed at lowering (frame
permutation) alongside the Fox copy/discard absorption. Copy AND discard natural
⇒ both absorbed (copy = frame fork, discard = frame drop); comonoid laws +
copy_nat + cocommutativity (Δ;σ=Δ) hold by construction/congruence. The swap
absorption is a pure permutation (its own inverse) so it needs no sign — sound
under the TRIVIAL group; verified `id ≠ swap` stays distinct. Q1/SAFE."""

MARKOV = Enrichment(
    TRIVIAL, add=True, W=Supply(symmetric=True, comonoid="affine"),
)
"""``[cho-jacobs-2019]`` semicartesian/affine: a Markov category IS symmetric
monoidal, so swaps are absorbed at lowering (frame permutation). ONLY discard is
natural (absorbed); copy is a genuine comonoid cell — NOT absorbed, so copy_nat
does NOT hold (deterministic ≠ stochastic). Absorbing swaps does NOT touch the
copy-non-naturality guard (swap and copy are independent).

``hashcons=False`` is the DETERMINISM knob OFF (the markov≠cartesian distinction,
Fox's theorem): a box is a STOCHASTIC map, so REBUILD must NOT merge two ``f``
cells that share ``(op, canon_src)`` — they are distinct samples. This knob does
NOT protect the comonoid counit: because each output wire of a rewrite is merged
separately, firing the two counit laws ``Δ;(ε⊗id)=id`` / ``Δ;(id⊗ε)=id`` puts BOTH
copy legs on the input wire and makes copy natural (cartesian). The markov theory
therefore deliberately omits the counit (see ``ehyp/theories/markov.py``) and
is partial, not complete. Q1/SAFE."""

COMPACT_CLOSED = Enrichment(
    Z2, add=True, W=Supply(symmetric=True, duals=True),
)
"""Compact closed (symmetric + cups/caps). Swaps absorbed at lowering (frame
permutation); snake/yanking absorbed by the `SnakeYank` canonizer — cup/cap lower as
cells and a zig-zag is straightened during saturation (a replayable structural step),
the compact-closed analogue of Frobenius spider fusion. Q2/AMBER."""

RIGID = Enrichment(
    TRIVIAL, add=True, W=Supply(duals=True),
)
"""``[selinger]`` rigid (autonomous): left/right duals + cups/caps, NOT symmetric.
Snake/yanking via the `SnakeYank` canonizer (cup/cap as cells, straightened during
saturation). AMBER."""

PIVOTAL = Enrichment(
    TRIVIAL, add=True, W=Supply(duals=True),
)
"""``[selinger]`` pivotal (rigid + ``A** = A``): the snake is inherited from the
rigid fragment (the `SnakeYank` canonizer); the pivotal dual-coherence is structural.
AMBER."""

RIBBON = Enrichment(
    BRAID, add=True, W=Supply(braided=True, duals=True),
)
"""``[selinger]`` ribbon (pivotal + braided + twist θ). OUT tier — the braid
(σ²≠1) and twist are genuine cells, NOT absorbed; only the planar snake fragment
is absorbed at lowering. derive_tier ⇒ OUT (G=Braid)."""

FROBENIUS = Enrichment(
    Z2, add=True, W=Supply(symmetric=True, frobenius=("Spider",)),
)
"""``[carboni-walters-1987]`` special commutative Frobenius. Frobenius algebras
live in a SYMMETRIC monoidal category, so swaps absorb (σ²=id, frame permutation).
Spider fusion via the `SpiderFusion` canonizer rung (connected same-colour spiders
fuse to one cell; congruence then closes). RED tier. Q2."""

ZX = Enrichment(
    Z2, add=True,
    W=Supply(symmetric=True, frobenius=("spider",), colours_on_sign=("Z", "X"),
             involutions=("H",)),
)
"""``[coecke-duncan-2011]`` ZX-calculus — the fast universal core (colour on the
wire type). The op is a single colourless ``("spider",)``; the Z/X colour rides the
enriched-UF sign group G=ℤ/2 (``colours_on_sign``: Z=σ0 reference, X=σ1), and the phase
rides the value overlay. ``X = the reference spider conjugated by an H`` — and an H
IS the σ=1 UF edge (``involutions``), so colour-change ``H;Z(α);H = X(α)`` is definitional
(no rule at all): H;Z;H and X produce the identical carrier state. The σ-aware store
(``2·root+σ`` hashcons) keeps same-colour neighbours fusing and cross-colour ones apart
without the colour ever entering the op key; the interpreted matcher's colour guard gates the
cross-colour interaction rules (bialgebra/Hopf/copy). Extraction recolours (folds σ
back into Z/X). The ZX category is symmetric (dagger-compact); swaps absorb at lowering.
RED. Q2."""

ZX_EXPLICIT = Enrichment(
    Z2, add=True, Q_uf=PhaseGroupSpec(colours=("Z", "X")),
    W=Supply(symmetric=True, frobenius=("Z", "X")),
)
"""ZX with the Hadamard as an explicit box (not the ℤ/2 sign-fold), so the interaction
rules that mention ``H`` — colour-change ``H;Z(α);H = X(α)`` above all — are matchable
and fire as explicit rules. Spider fusion stays absorbed (`SpiderFusion`). The
``[vandewetering-2020-zx-calculus]`` ruleset presented explicitly — same configurable
mechanism as "frobenius on a lower carrier": what an enrichment absorbs is its choice.
RED."""

ZX_ABSORBED = Enrichment(
    Z2, add=True, Q_uf=PhaseGroupSpec(colours=("Z", "X")),
    W=Supply(symmetric=True, frobenius=("Z", "X"), duals=True, absorb_pi_commute=True),
)
"""ZX with spider fusion, π-commute, and the cross-colour cap/cup yank absorbed (the
omelets-&-onions ladder). H is a box. Colour-change is not absorbed: it fires as a
phase-variable rule through the interpreted variadic matcher (any arity, both paths), a
van der Wetering rule (h), not fundamental normalisation. `PiCommute` absorbs the
state/effect-degenerate case of rule (π) — a bare state/effect commuting through an
opposite-colour phase-π spider. `SnakeYank(colours=("Z","X"))` — the compact-closed snake
rung in its phase-carrying mode — absorbs the cross-colour cap/cup snake (a
Bell-state/Bell-effect pair of opposite colours sharing one wire straightens into two
phase-carrying spiders in series). RED."""

BRAIDED = Enrichment(BRAID, add=True)
"""``[selinger]`` braided (σ²≠1). OUT tier — naive saturation diverges."""


# Reverse registry (value-keyed; Enrichment is frozen+hashable) so ``.name``/repr
# surface the doctrine a human selected. Byte-identical presets (RIGID≡PIVOTAL)
# collapse to whichever registers last — they ARE the same enrichment.
_PRESET_NAMES: dict[Enrichment, str] = {
    _replace(v, h=-1): n for n, v in list(globals().items())
    if isinstance(v, Enrichment) and n.isupper()
}


# Explicit-descent ladder (SEMANTICS §10.6). A doctrine's intermediate explicit
# rungs are sibling enrichments that present the same doctrine with a layer of structure
# de-absorbed (firing as rules) rather than absorbed — e.g. ZX (colour-on-σ, spider fusion
# absorbed) descends to ZX_ABSORBED (op-colour) and ZX_EXPLICIT (H a box). These are genuine,
# distinct enrichment points — there is no purely-structural derivation of ZX_ABSORBED from
# ZX — so they are declared here as doctrine data (value-keyed, h-normalised), next to the
# presets, and read polymorphically by the Theorem sweep via ``descent_rungs``: the test
# harness carries no doctrine name, no ``if doctrine ==``. A doctrine with no declared siblings
# gets the generic opaquify-to-SYMMETRIC bottom rung only (which applies to every doctrine).
# Explicit sibling enrichments for the other doctrines (FROBENIUS_EXPLICIT, …) can be added
# here and enter the ladder with no harness change.
_DESCENT_RUNGS: dict[Enrichment, tuple] = {
    _replace(ZX, h=-1): (ZX_ABSORBED, ZX_EXPLICIT),
}


def descent_rungs(e: Enrichment) -> tuple:
    """The doctrine's intermediate explicit-descent rungs (SEMANTICS §10.6) — sibling enrichments
    that fire a de-absorbed structural layer. Value-keyed, h-normalised; empty ⇒ only the
    generic opaquify bottom rung applies. Polymorphic — no doctrine name, no branch."""
    return _DESCENT_RUNGS.get(_replace(e, h=-1), ())


__all__ = [
    "Enrichment", "Supply", "Group", "TRIVIAL", "Z2", "Z", "BRAID", "Tier", "Quadrant",
    "derive_tier", "quadrant_of", "assert_quadrant", "descent_rungs",
    "MONOIDAL", "SYMMETRIC", "CARTESIAN", "MARKOV", "COMPACT_CLOSED",
    "RIGID", "PIVOTAL", "RIBBON", "FROBENIUS", "ZX", "ZX_EXPLICIT", "ZX_ABSORBED", "BRAIDED",
]
