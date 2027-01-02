"""Tests that do not need PyVista, which lacks wheels for some free-threaded builds."""

from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import sysconfig

import numpy as np
import pymeshfix
import pytest


def test_clean_from_threads() -> None:
    # cube with one triangle missing
    v = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], dtype=np.float64)
    f = np.array(
        [
            [0, 2, 3],
            [0, 3, 1],
            [0, 1, 5],
            [0, 5, 4],
            [1, 3, 7],
            [1, 7, 5],
            [3, 2, 6],
            [3, 6, 7],
            [2, 0, 4],
            [2, 4, 6],
            [4, 5, 7],
        ],
        dtype=np.int32,
    )
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda _: pymeshfix.clean_from_arrays(v, f), range(100)))
    for v_out, f_out in results:
        assert v_out.shape == (8, 3)
        assert f_out.shape == (12, 3)
        np.testing.assert_array_equal(v_out, results[0][0])
        np.testing.assert_array_equal(f_out, results[0][1])


@pytest.mark.skipif(
    not sysconfig.get_config_var("Py_GIL_DISABLED"), reason="needs free-threaded Python"
)
def test_gil_stays_disabled() -> None:
    # subprocess because other test dependencies could enable the GIL
    code = "import sys, pymeshfix; assert not sys._is_gil_enabled()"
    subprocess.run([sys.executable, "-c", code], check=True)
