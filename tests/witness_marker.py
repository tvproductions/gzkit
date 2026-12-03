"""The witness marker a run inherits, built by the runners' own `witnessing` (GHI #1422).

Shared by the tests that set a marker above the code they drive, so each builds it the
way a real ancestor witness publishes it rather than restating its format.
"""

import os
from typing import TYPE_CHECKING
from unittest import mock

from gzkit.red_witness import WITNESS_TREES_ENV, witnessing

if TYPE_CHECKING:
    from pathlib import Path


def marker_above(outermost: tuple[Path, ...], *inner: tuple[Path, ...]) -> dict[str, str]:
    """Return the marker inherited under witnesses of each ``(root, *trees)``, outermost first.

    Returns:
        ``{WITNESS_TREES_ENV: value}``, to patch into ``os.environ``.

    """
    value = ""
    for root, *trees in (outermost, *inner):
        with mock.patch.dict(os.environ):
            if value:
                os.environ[WITNESS_TREES_ENV] = value
            else:
                os.environ.pop(WITNESS_TREES_ENV, None)
            with witnessing(root, *trees):
                value = os.environ[WITNESS_TREES_ENV]
    return {WITNESS_TREES_ENV: value}
