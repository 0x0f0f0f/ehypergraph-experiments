"""
``ehyp.core._valuegroup`` — the enriched union-find's groups (the algebraic seam).

The enriched UF pointer carries ``(σ ∈ G, v ∈ Q_uf)`` (SEMANTICS §3.4). Both channels are
groups — this module is the one place their algebra lives, as real subclasses of an abstract
:class:`Group`. A callsite that needs the σ-fold, the v-fold, the tier contribution, or the UF
adapter does not branch on a doctrine spec or an enum: it calls a method / reads a property on
the abstract ``Group`` and the concrete subclass specializes. There is no
``GroupSpec`` enum and no ``from_spec`` name-switch: ``Enrichment.G`` / ``Enrichment.Q_uf`` hold
``Group`` objects directly.

Concrete groups:

  * :class:`Trivial`         — the one-element group ``{0}`` (no enrichment).
  * :class:`Sign`            — ``ℤ/2`` (the orientation/colour parity σ; XOR fold, self-inverse).
  * :class:`AdditiveInt`     — additive ``ℤ`` (a signed-int weight on ``v``).
  * :class:`PhaseCodec`      — a rational phase ``ℚ/2ℤ`` encoded into ``ℤ`` (ABELIAN ⇒ numba fold).
  * :class:`FreeProductPhase`— the NON-abelian free product ``⁎_c (ℚ/2ℤ)`` (multi-colour ZX
                               ``(1,1)`` fragment); folded in Python via :class:`ValuedUF`.
  * :class:`Braid`           — the braid group (σ²≠id, OUT tier); non-numba, GeneralUF only.

Each group SELF-DESCRIBES (algebraic properties, NOT doctrine flags):

  * ``identity`` / ``compose`` / ``inverse`` — the group ops (Zucker union-find-groupoid;
    path-compression re-folds labels, so invertibility is mandatory, SEMANTICS §3.5).
  * ``is_trivial``  — the ``{e}`` group (quadrant carve reads this, not ``is GroupSpec.TRIVIAL``).
  * ``tier``        — this group's contribution to the SEMANTICS tier lattice join (``derive_tier``
                      folds ``max`` over the group + the canonizers, no class-name string set).
  * ``numba_fold``  — how the int64 UF column folds this group: ``'xor'`` (ℤ/2), ``'add'`` (ℤ/phase),
                      or ``''`` (Python-only ⇒ the fast :class:`IntUF` cannot carry it; a GeneralUF
                      (:class:`ValuedUF`) must). The value/sign FOLD is thus selected by the group's
                      OWN description — the numba kernel is a specialised fast path the group opts into.
  * ``build_group()`` — the concrete value group to hand the UF. A ready group returns ``self``; a
                      hashable descriptor (:class:`PhaseGroupSpec`) builds its stateful codec. Callers
                      say ``e.Q_uf.build_group()`` generically — no ``isinstance`` switch.

No colour is hardcoded — colour sets are DATA (``FreeProductPhase`` / ``PhaseGroupSpec`` are generic
over any hashable colour and any abelian phase group element supporting ``+`` / unary ``-``).
"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, ClassVar


class Group(abc.ABC):
    """A group carried on an enriched-UF channel (σ ∈ G or v ∈ Q_uf). Concrete subclasses
    specialise ``identity``/``compose``/``inverse``; every callsite is generic over this base
    (no enum/type match)."""

    is_trivial: ClassVar[bool] = False
    """True iff this is the one-element group ``{e}`` (the quadrant carve reads this)."""

    tier: ClassVar[str] = "SAFE"
    """This group's contribution to the tier lattice (``derive_tier`` joins with the canonizers)."""

    numba_fold: ClassVar[str] = ""
    """How the int64 UF column folds this group: ``'xor'`` / ``'add'`` / ``''`` (Python-only)."""

    @property
    @abc.abstractmethod
    def identity(self) -> Any: ...
    @abc.abstractmethod
    def compose(self, a: Any, b: Any) -> Any: ...
    @abc.abstractmethod
    def inverse(self, a: Any) -> Any: ...

    def build_group(self) -> "Group":
        """The concrete value group to hand the UF. A ready group IS its own value group; a
        hashable descriptor overrides this to build its stateful codec (generic callsite)."""
        return self


# Back-compat alias — ``ValueGroup`` was the old Protocol name for the ``Q_uf`` factor.
ValueGroup = Group


@dataclass(frozen=True)
class Trivial(Group):
    """The one-element group ``{0}`` — no enrichment (σ or v always the identity)."""

    is_trivial: ClassVar[bool] = True
    numba_fold: ClassVar[str] = "add"     # folding 0s is a no-op on the additive column
    is_additive_int: ClassVar[bool] = True

    @property
    def identity(self) -> int:
        return 0

    def compose(self, a: int, b: int) -> int:
        return 0

    def inverse(self, a: int) -> int:
        return 0


@dataclass(frozen=True)
class Sign(Group):
    """``ℤ/2`` — the orientation / colour-parity group σ. Composes by XOR, self-inverse
    (σ²=id), numba-folded on the sign column. A symmetric swap, a ZX Hadamard, a Frobenius
    involution all ride this ONE group. Carrying a signed orientation IS an AMBER-tier
    capability (``tier='AMBER'`` — a symmetric-monoidal signed swap; the tier lattice joins it
    with the canonizers, so a trivial-sign cartesian stays SAFE while a ℤ/2 symmetric is AMBER)."""

    tier: ClassVar[str] = "AMBER"
    numba_fold: ClassVar[str] = "xor"
    is_additive_int: ClassVar[bool] = False

    @property
    def identity(self) -> int:
        return 0

    def compose(self, a: int, b: int) -> int:
        return a ^ b

    def inverse(self, a: int) -> int:
        return a                          # ℤ/2 is self-inverse


@dataclass(frozen=True)
class AdditiveInt(Group):
    """The additive integers ``(ℤ, +)`` — a signed-int weight on ``v`` (numba add-fold)."""

    numba_fold: ClassVar[str] = "add"
    is_additive_int: ClassVar[bool] = True

    @property
    def identity(self) -> int:
        return 0

    def compose(self, a: int, b: int) -> int:
        return a + b

    def inverse(self, a: int) -> int:
        return -a


@dataclass(frozen=True)
class Braid(Group):
    """The braid group ``B_n`` (σ²≠id) — the OUT tier.

    The true group is non-abelian (``compose`` = crossing-word concatenation), so it is not
    exactly numba-foldable; carried faithfully it needs the polymorphic GeneralUF
    (:class:`ValuedUF`), which the shipping engine does not build. On the fast :class:`IntUF`
    the braid is approximated by its ℤ/2 abelianization — the crossing parity (``B_n → ℤ/2`` via
    writhe mod 2), an XOR fold (``numba_fold='xor'``). ``tier='OUT'`` records that naive
    saturation on this abelianized approximation diverges (the full non-abelian data is exactly
    what the fast column drops). This ℤ/2-approximation-vs-true-group gap is the one place
    where the numba fold does not call the group's own ``compose``."""

    tier: ClassVar[str] = "OUT"
    numba_fold: ClassVar[str] = "xor"     # ℤ/2 crossing-parity abelianization on the fast column
    is_additive_int: ClassVar[bool] = False

    @property
    def identity(self) -> tuple:
        return ()

    def compose(self, a: tuple, b: tuple) -> tuple:
        """The true (non-abelian) op — a free group on the crossing generators σᵢ: concatenate
        the reduced words and cancel adjacent inverses ``σᵢ·σᵢ⁻¹`` (a real group, not a free
        monoid where inverses never cancel). Carried faithfully by the
        polymorphic :class:`ValuedUF`; the fast :class:`IntUF` still uses the ℤ/2 writhe-parity
        abelianization (``numba_fold='xor'``). Not the full braid group (the braid relations
        σᵢσᵢ₊₁σᵢ=σᵢ₊₁σᵢσᵢ₊₁ are not imposed) — a faithful free-group refinement of the parity."""
        w = list(a)
        for g in b:
            if w and w[-1] == -g:
                w.pop()                   # σᵢ · σᵢ⁻¹ cancels — the free-group reduction
            else:
                w.append(g)
        return tuple(w)

    def inverse(self, a: tuple) -> tuple:
        return tuple(-x for x in reversed(a))

    def decompose(self, a: tuple) -> list:
        """The braid word as its ORDERED list of crossing generators (each ``σᵢ`` / ``σᵢ⁻¹`` a
        recorded braided leg-canon move) — NOT the ℤ/2 parity. The word itself IS the witness."""
        return list(a)


@dataclass(frozen=True)
class PhaseCodec(Group):
    """A rational phase group ``(ℚ/2ℤ, +)`` encoded into ``ℤ`` via a fixed denominator ``D``:
    a phase ``p`` (in π-units mod 2) is the integer ``round(p·D)``; addition of encoded integers
    = addition of phases; ``% (2·D)`` at read time realises ``mod 2``. ABELIAN ⇒ the numba
    additive fold is exact for any phases whose denominators divide ``D``. Used for the
    single-colour ``(1,1)`` fragment where the value is a plain sum."""

    denominator: int
    numba_fold: ClassVar[str] = "add"
    is_additive_int: ClassVar[bool] = True

    @property
    def identity(self) -> int:
        return 0

    def compose(self, a: int, b: int) -> int:
        return a + b

    def inverse(self, a: int) -> int:
        return -a

    def encode(self, phase: Fraction) -> int:
        n = phase * self.denominator
        if n.denominator != 1:
            raise ValueError(
                f"phase {phase} not representable at denominator {self.denominator}")
        return int(n) % (2 * self.denominator)

    def decode(self, code: int) -> Fraction:
        return Fraction(code % (2 * self.denominator), self.denominator)


# ─── the non-abelian free product (multi-colour ZX (1,1) fragment) ───────────

# A word is a tuple of (colour, phase) letters in reduced form: no two ADJACENT
# letters share a colour, and no letter has the zero/identity phase (dropped).
Letter = tuple[Any, Any]        # (colour, abelian-phase-element)
Word = tuple[Letter, ...]


def _reduce(word: Word, zero, modulus=None) -> Word:
    """Reduce a word: merge adjacent same-colour letters by adding phases (the colour's
    abelian group ``+``), drop identity-phase letters. The free-product normal form. When
    ``modulus`` is set (e.g. ``2`` for ZX π-units), every phase is taken ``mod modulus`` so
    equal phases (``½`` and ``5/2``) share a normal form — the pyzx ``set_phase … % 2``."""
    def norm(p):
        return p % modulus if modulus is not None else p
    out: list[Letter] = []
    for colour, phase in word:
        phase = norm(phase)
        if out and out[-1][0] == colour:
            merged = norm(out[-1][1] + phase)
            out.pop()
            if merged != zero:
                out.append((colour, merged))
        elif phase != zero:
            out.append((colour, phase))
    return tuple(out)


@dataclass
class FreeProductPhase(Group):
    """The free product ``⁎_c A`` of one abelian phase group ``A`` per colour ``c`` — the
    value group of the ``(1,1)`` fragment of a MULTI-colour PROP (ZX). Elements are reduced
    WORDS interned to ``int64`` ids for the UF column; the fold is Python (``numba_fold=''``),
    since ``compose`` is concatenation-with-reduction, not integer ``+``.

    Generic over the colour set and the phase group: ``zero`` is the phase group's additive
    identity (default ``Fraction(0)``); phases combine by their own ``+`` / unary ``-``."""

    zero: Any = field(default_factory=lambda: Fraction(0))
    numba_fold: ClassVar[str] = ""
    is_additive_int: ClassVar[bool] = False
    modulus: Any = None            # e.g. 2 for ZX π-units (phase reduced mod 2)
    _words: list[Word] = field(default_factory=lambda: [()])   # id 0 ≡ empty word (identity)
    _ids: dict[Word, int] = field(default_factory=lambda: {(): 0})

    def intern(self, word: Word) -> int:
        w = _reduce(tuple(word), self.zero, self.modulus)
        i = self._ids.get(w)
        if i is None:
            i = len(self._words)
            self._words.append(w)
            self._ids[w] = i
        return i

    def elem(self, code: int) -> Word:
        return self._words[code]

    def letter(self, colour, phase) -> int:
        """The one-letter word ``[(colour, phase)]`` — a single ``(1,1)`` spider."""
        return self.intern(((colour, phase),))

    @property
    def identity(self) -> int:
        return 0

    def compose(self, a: int, b: int) -> int:
        return self.intern(self._words[a] + self._words[b])

    def inverse(self, a: int) -> int:
        return self.intern(tuple((c, -p) for c, p in reversed(self._words[a])))


class ValuedUF:
    """A lightweight union-find whose edges carry a :class:`Group` element — the general
    ``Q_uf`` overlay, a.k.a. GeneralUF. The polymorphic sibling of the fast
    :class:`IntUF`: it works for any group via ``compose``/``inverse`` (a non-abelian
    ``numba_fold=''`` group must use it). Shares the ``UnionFind`` verb surface —
    ``fresh``/``canon``/``assert_eq``/``eq`` — so callers treat the equality
    authority uniformly; the only difference is that ``canon`` returns ``(root, g)`` (one
    general group label) rather than ``IntUF``'s abelian ``(root, σ, v)``. Path
    compression is intentionally omitted (a non-abelian residual does not reduce to an int
    the numba path could fold; Zucker, *union-find-groupoid*)."""

    def __init__(self, group: Group) -> None:
        self.group = group
        self._parent: dict[int, int] = {}
        self._label: dict[int, Any] = {}     # label[x]: relation x → parent[x]
        self._next = 0

    # ── the shared equality-authority verb surface ──────────────────────────
    # ``ValuedUF`` speaks the same verbs as ``UnionFind`` (``fresh``/``canon``/
    # ``assert_eq``/``eq``) so a caller reads "the equality authority" uniformly and never
    # branches on IntUF-vs-ValuedUF. The one difference is the label shape: the
    # numba ``IntUF`` splits the enrichment into two abelian columns ``(σ, v)`` and its
    # ``canon`` returns ``(root, σ, v)``; ``ValuedUF`` carries one element of a general
    # (possibly non-abelian) group, so its ``canon`` returns ``(root, g)``. It is a
    # sibling adapter of the same seam, not a subclass forced into the abelian triple.
    def fresh(self) -> int:
        """Allocate a fresh wire id (standalone use; as the phase overlay the ids are the
        shared numba wire namespace and this is not called)."""
        w = self._next
        self._next += 1
        self._parent[w] = w
        return w

    def canon(self, x: int):
        g = self.group
        acc = g.identity
        cur = x
        while self._parent.get(cur, cur) != cur:
            acc = g.compose(acc, self._label[cur])
            cur = self._parent[cur]
        return cur, acc

    def eq(self, a: int, b: int) -> bool:
        """Same e-class (same root) — the ``UnionFind.eq`` verb."""
        return self.canon(a)[0] == self.canon(b)[0]

    def rel(self, a: int, b: int):
        """The group value accumulated going ``a → b`` (defined only when a,b share a
        root) — the ValuedUF reading of ``canon(a) ⊖ canon(b)``."""
        ra, ga = self.canon(a)
        rb, gb = self.canon(b)
        if ra != rb:
            raise ValueError("rel() of unrelated wires")
        return self.group.compose(ga, self.group.inverse(gb))

    def assert_eq(self, a: int, b: int, r=None) -> None:
        """Adjoin the labelled morphism ``a → b = r`` — the ``UnionFind.assert_eq`` verb
        (one general group label ``r``, where ``IntUF`` takes the split ``sign, val``)."""
        g = self.group
        if r is None:
            r = g.identity
        ra, ga = self.canon(a)
        rb, gb = self.canon(b)
        if ra == rb:
            return
        self._parent[ra] = rb
        self._label[ra] = g.compose(g.compose(g.inverse(ga), r), gb)

    # back-compat alias — ``union`` was the old name for ``assert_eq``.
    union = assert_eq


@dataclass(frozen=True)
class PhaseGroupSpec:
    """A HASHABLE descriptor for a phase value group, carried in ``Enrichment.Q_uf`` (which must
    stay frozen/hashable — it is embedded in cell rows). The stateful interner
    (:class:`FreeProductPhase`) / :class:`PhaseCodec` and the overlay are built FROM this spec by
    the carrier via ``build_group()`` — a GENERIC call, no name switch. ``colours`` is the
    doctrine's colour set (DATA — ``("Z","X")`` for ZX, any labels; not hardcoded).

    The phase is the enriched-UF VALUE ``v`` — the enrichment ANALYSIS value on the UF label (egg's
    ``make``/``merge``; a group element per Zucker). WITHIN one σ-sector the phase is a SINGLE
    abelian colour ⇒ it rides the FAST numba ``v`` column via an abelian :class:`PhaseCodec`."""

    colours: tuple = ("Z", "X")
    denominator: int = 720720   # lcm(1..16) — every small-rational phase (+ their sums) is exact

    # Self-description (mirrors :class:`Group` so ``derive_tier``/quadrant read it uniformly).
    is_trivial: ClassVar[bool] = False
    tier: ClassVar[str] = "SAFE"
    numba_fold: ClassVar[str] = "add"
    is_additive_int: ClassVar[bool] = True

    def build_group(self) -> PhaseCodec:
        """The abelian phase codec carrying ``v`` on the fast numba fold (colour is on σ/op-key)."""
        return PhaseCodec(denominator=self.denominator)


# There is no separate ``_phase_uf`` value-group overlay: a phased spider is a store cell
# whose phase rides the one enriched analysis value. ``ValuedUF`` remains as the general
# value-group union-find primitive (it carries a non-abelian braid faithfully; see
# test_braid_faithful).


# ─── the concrete group singletons (replace the old ``GroupSpec`` enum) ──────
TRIVIAL = Trivial()
Z2 = Sign()
Z = AdditiveInt()
BRAID = Braid()


__all__ = ["Group", "ValueGroup", "Trivial", "Sign", "AdditiveInt", "Braid",
           "PhaseCodec", "FreeProductPhase", "ValuedUF", "PhaseGroupSpec",
           "Word", "Letter",
           "TRIVIAL", "Z2", "Z", "BRAID"]
