"""Per-test xfail rail for the carrier conformance notebook (tests/core/carrier.py).

The rail lives here because marimo's ``@app.cell`` does not stack with other
decorators, so we apply strict-xfail at collection time. Only tests whose
underlying Carrier feature is not implemented are marked.
"""
import pytest

from tests._harness import _UNWIRED_EXCEPTIONS

# Tests in tests/core/carrier.py blocked on an unimplemented Carrier feature.
# Currently empty (``Carrier.union`` absorbs the other store, so
# ``test_union_homomorphism`` passes). Add a test name here to strict-xfail it.
_STILL_UNWIRED: set[str] = set()


def pytest_collection_modifyitems(config, items):
    for item in items:
        if (item.fspath.basename == "carrier.py"
                and item.fspath.dirpath().basename == "core"
                and item.name in _STILL_UNWIRED):
            item.add_marker(
                pytest.mark.xfail(
                    strict=True,
                    raises=_UNWIRED_EXCEPTIONS,
                    reason="carrier-unwired",
                )
            )
