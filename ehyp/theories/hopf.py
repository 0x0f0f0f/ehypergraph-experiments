"""
``hopf`` — a (non-commutative) Hopf algebra: a monoid ``(m, u)`` + comonoid
``(n, v)`` interacting via the bialgebra laws, with an antipode ``s``.

Status: complete (all twelve axioms of the chyp presentation).

Authored with ``bind(discopy.symmetric)`` (the bialgebra law needs the swap ``sw``);
the five generators ``m, u, n, v, s`` are named ``HoleBox`` holes on a single wire
object ``A``. Axioms transcribed verbatim from chyp (github.com/akissinger/chyp)
``examples/hopf.chyp``.

Cite: ``[chyp/hopf.chyp]``; ``[street-quantum-groups]``; mathlib
``HopfAlgebra``.
"""
from __future__ import annotations

import discopy.symmetric as sym

from ehyp.rewrite import Theory, bind

R = bind(sym)

# Concrete object: the Hopf structure lives on a single fixed algebra ``A``; a
# ``VarTy`` would clash with the empty type ``I`` of the unit/counit (the empty
# ``Ty()`` is base, not ``_VarTy``).
A = sym.Ty("A")
EMPTY = sym.Ty()
sw = sym.Swap(A, A)
id_A = sym.Id(A)

m = R.HoleBox("m", A @ A, A)      # multiplication  2 → 1
u = R.HoleBox("u", EMPTY, A)          # unit            0 → 1
n = R.HoleBox("n", A, A @ A)      # comultiplication 1 → 2
v = R.HoleBox("v", A, EMPTY)          # counit          1 → 0
s = R.HoleBox("s", A, A)          # antipode        1 → 1

# (m, u) is a monoid
ASSOC = R.equation((m @ id_A) >> m, (id_A @ m) >> m, name="assoc")
UNIT_L = R.equation((u @ id_A) >> m, id_A, name="unitL")
UNIT_R = R.equation((id_A @ u) >> m, id_A, name="unitR")

# (n, v) is a comonoid
COASSOC = R.equation(n >> (n @ id_A), n >> (id_A @ n), name="coassoc")
COUNIT_L = R.equation(n >> (v @ id_A), id_A, name="counitL")
COUNIT_R = R.equation(n >> (id_A @ v), id_A, name="counitR")

# bialgebra: m;n == (n⊗n);(id⊗sw⊗id);(m⊗m)
BIALG = R.equation(
    m >> n,
    (n @ n) >> (id_A @ sw @ id_A) >> (m @ m),
    name="bialg",
)
UCP = R.equation(u >> n, u @ u, name="ucp")
VCP = R.equation(m >> v, v @ v, name="vcp")
UV = R.equation(u >> v, sym.Id(EMPTY), name="uv")

# antipode laws
ANTI_L = R.equation(n >> (s @ id_A) >> m, v >> u, name="antiL")
ANTI_R = R.equation(n >> (id_A @ s) >> m, v >> u, name="antiR")

axioms: Theory = R.theory(
    ASSOC, UNIT_L, UNIT_R,
    COASSOC, COUNIT_L, COUNIT_R,
    BIALG, UCP, VCP, UV,
    ANTI_L, ANTI_R,
    name="hopf",
)

__all__ = [
    "axioms", "R", "m", "u", "n", "v", "s",
    "ASSOC", "UNIT_L", "UNIT_R", "COASSOC", "COUNIT_L", "COUNIT_R",
    "BIALG", "UCP", "VCP", "UV", "ANTI_L", "ANTI_R",
]
