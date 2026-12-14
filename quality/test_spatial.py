"""Small deterministic checks for the experimental caller."""
import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd
import scipy.sparse as sp

from STHD import spatial, train


def sample(counts):
    n = len(counts)
    obs = pd.DataFrame({"array_row": np.arange(n) // 4, "array_col": np.arange(n) % 4})
    return SimpleNamespace(
        adata=SimpleNamespace(obs=obs, X=sp.csr_matrix(counts, dtype=np.float32)),
        lambda_cell_type_by_gene_matrix=np.array([[0.99, 0.01], [0.01, 0.99]]),
    )


class SpatialTests(unittest.TestCase):
    def test_depth_moments(self):
        depth = np.array([1.0, 0.0, 3.0])
        probs = np.array([[0.25, 0.75], [0, 1], [1, 0]], dtype="f")
        expected = np.stack([np.ones(3), depth, depth**2]) @ probs
        np.testing.assert_allclose(spatial._moments(probs, depth), expected)

    def test_update_matches_dense_reference(self):
        rng = np.random.default_rng(7)
        F = rng.normal(size=(4, 3)).astype("f")
        P = rng.dirichlet(np.ones(3), size=4).astype("f")
        # Include an isolated site and different weights for the two rings.
        graph = sp.csr_matrix(
            [[0, 1.8, 0.36, 0], [1.8, 0, 1.8, 0], [0.36, 1.8, 0, 0], [0, 0, 0, 0]],
            dtype=np.float32,
        )
        depth = np.array([4.0, 1.0, 0.0, 8.0])
        rate = np.log([4.0, 2.0, 7.0])
        bias = np.array([-1.0, -2.0, -3.0])
        expected = F + depth[:, None] * rate + bias + graph @ P
        expected = np.exp((expected - expected.max(axis=1, keepdims=True)) * 0.6)
        expected /= expected.sum(axis=1, keepdims=True)
        out = np.empty_like(P)
        spatial._update(
            F, P, out, graph.indptr, graph.indices, graph.data, depth, rate, bias, 0.6
        )
        np.testing.assert_allclose(out, expected, atol=1e-6)

    def test_background_mixture(self):
        # Equal type masses, each with 15% off-type reads.
        data = sample([[85, 15]] * 8 + [[15, 85]] * 8)
        F, depth = spatial._expression(data)
        np.testing.assert_array_equal(depth, np.full(16, 100.0))
        prof = 0.99 * data.lambda_cell_type_by_gene_matrix + 0.01 * 0.5
        # 0.3 is closest to the observed mixture. It bins to 0.2.
        levels = np.array([0.08, 0.2, 0.4, 0.65, 0.85])
        fraction = levels[np.argmin(np.abs(levels - 0.3))]
        expected = data.adata.X @ np.log((1 - fraction) * prof + fraction * 0.5).T
        expected -= 100.1  # rate term: (depth + 0.1) * profile sum, here 1 for both types
        np.testing.assert_allclose(F, expected, rtol=1e-6)

    def test_separated_types(self):
        data = sample([[30, 0]] * 8 + [[0, 30]] * 8)
        result = train.train(data, caller="spatial")
        np.testing.assert_allclose(result.sum(1), 1)
        np.testing.assert_array_equal(result.argmax(1), [0] * 8 + [1] * 8)
        np.testing.assert_array_equal(result, train.train(data, caller="spatial"))

    def test_zero_counts(self):
        data = sample([[0, 0]] * 16)
        np.testing.assert_allclose(train.train(data, caller="spatial"), 0.5)

    def test_unsupported_options(self):
        for kwargs in (dict(caller="bad"), dict(caller="spatial", epsilon=1e-8)):
            with self.assertRaises(ValueError):
                train.train(None, **kwargs)


if __name__ == "__main__":
    unittest.main()
