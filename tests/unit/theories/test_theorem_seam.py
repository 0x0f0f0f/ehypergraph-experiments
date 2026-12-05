"""Unit coverage for the ``Theorem`` seam itself — exercises the paths
the catalog sweep does NOT hit (the deferred backends' applicability + SKIP, the
coarity-1 probe, override resolution, and the reprs), so none of it is dead."""
from __future__ import annotations

import ehyp.core as C
from ehyp.rewrite import Box, Ty
from ehyp.theories.monoidal import axioms
from tests._theorem import SKIP, Theorem, _is_coarity_1

X = Ty("X")
_F = Box("f", X, X)


def _thm(**kw) -> Theorem:
    # f ≅ f is reflexivity: holds in any doctrine, no rule firings needed.
    return Theorem(exprs=[_F, _F], theory=axioms, home=C.MONOIDAL, **kw)


def test_coarity_1_probe_true_for_term():
    assert _is_coarity_1(_thm()) is True


def test_coarity_probe_false_for_spider():
    import discopy.frobenius as fr
    s = fr.Spider(2, 2, fr.Ty("Y"))
    assert _is_coarity_1(Theorem(exprs=[s, s], theory=axioms, home=C.FROBENIUS)) is False


def test_egg_backend_skips_with_reason_on_coarity_gt1():
    import discopy.frobenius as fr
    s = fr.Spider(2, 2, fr.Ty("Y"))
    thm = Theorem(exprs=[s, s], theory=axioms, home=C.FROBENIUS, backends=("egg",))
    # (FROBENIUS also emits an opaquify-descent config — scope to the egg cells.)
    cells = [thm.check(c) for c in thm.configs() if c.run.backend == "egg"]
    assert cells and all(c.status == SKIP and "coarity-1" in c.reason for c in cells)


def test_egg_backend_applicable_but_run_deferred_on_coarity1():
    cells = [_thm(backends=("egg",)).check(c) for c in _thm(backends=("egg",)).configs()]
    assert cells and all(c.status == SKIP and "not wired" in c.reason for c in cells)


def test_lean_backend_skips_when_gate_off(monkeypatch):
    monkeypatch.delenv("EHYP_LEAN_LIVE", raising=False)
    thm = _thm(backends=("lean",))
    cells = [thm.check(c) for c in thm.configs()]
    assert cells and all(c.status == SKIP and "LEAN_LIVE" in c.reason for c in cells)


def test_override_forces_skip():
    thm = _thm(overrides=((lambda cfg: True, SKIP),))
    cells = [thm.check(c) for c in thm.configs()]
    assert cells and all(c.status == SKIP for c in cells)


def test_matrix_green_and_reprs_render():
    thm = _thm()
    m = thm.matrix()
    assert m.ok and m.cells
    assert "config" in m._repr_markdown_()
    assert "Theorem" in thm._repr_markdown_()
    # .prove() runs without raising (reflexivity → proof may be None).
    thm.prove()
