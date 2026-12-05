"""``pytest_generate_tests`` — explode the ``Theorem`` catalog into one
isolated, individually-reported node per ``(theorem, config)`` cell."""
from __future__ import annotations

from tests.theories._catalog import catalog


def pytest_generate_tests(metafunc):
    if "matrix_cell" not in metafunc.fixturenames:
        return
    cells, ids = [], []
    for thm in catalog():
        for cfg in thm.configs():
            cells.append((thm, cfg))
            ids.append(f"{thm.name}[{cfg.id}]")
    metafunc.parametrize("matrix_cell", cells, ids=ids)
