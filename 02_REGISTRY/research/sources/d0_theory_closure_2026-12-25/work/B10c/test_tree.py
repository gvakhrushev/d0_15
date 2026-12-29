"""Regression checks for the B10c continuation solver. Run beside tree.py."""
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

import tree


class ContinuationTest(unittest.TestCase):
    def setUp(self):
        self.a = np.array([[1j, 2, 0, 0], [0, 0, 0, 0], [0, 0, -3j, 4]])
        self.failure = np.linalg.LinAlgError("forced nonconvergence")

    def test_primary(self):
        with patch.object(linalg, "svd", side_effect=AssertionError("unexpected retry")):
            u, s, vh = tree.svd(self.a)
        np.testing.assert_allclose((u*s) @ vh, self.a, atol=1e-14)

    def test_retry_on_original_matrix(self):
        a = self.a.copy()
        with patch.object(np.linalg, "svd", side_effect=self.failure), \
                patch.object(linalg, "svd", wraps=linalg.svd) as retry:
            u, s, vh = tree.svd(a)
        retry.assert_called_once_with(a, full_matrices=False, lapack_driver="gesvd")
        np.testing.assert_array_equal(a, self.a)
        np.testing.assert_allclose(s, [5, np.sqrt(5), 0], atol=1e-14)
        np.testing.assert_allclose((u*s) @ vh, a, atol=1e-14)

    def test_failed_retry_propagates(self):
        with patch.object(np.linalg, "svd", side_effect=self.failure), \
                patch.object(linalg, "svd", side_effect=self.failure), \
                self.assertRaises(np.linalg.LinAlgError):
            tree.svd(self.a)

    def test_invalid_matrix(self):
        for bad in (np.nan, np.inf, -np.inf):
            a = self.a.copy()
            a[0, 0] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                tree.svd(a)

    def test_bad_retry_is_rejected(self):
        u, s, vh = np.linalg.svd(self.a, full_matrices=False)
        # Opposite rescalings preserve the product but break orthonormality.
        for result in ((u, s + 1, vh), (2*u, s, vh / 2), (u, -s, -vh),
                       (u[:, ::-1], s[::-1], vh[::-1]), (u, s*np.nan, vh),
                       (u, s, vh*0)):
            with patch.object(np.linalg, "svd", side_effect=self.failure), \
                    patch.object(linalg, "svd", return_value=result), \
                    self.assertRaises(np.linalg.LinAlgError):
                tree.svd(self.a)

    def test_retry_cannot_silently_remove_null_space(self):
        u, s, vh = np.linalg.svd(self.a, full_matrices=False)
        truncated = u[:, :-1], s[:-1], vh[:-1]
        np.testing.assert_allclose((truncated[0]*truncated[1]) @ truncated[2],
                                   self.a, atol=1e-14)
        with patch.object(np.linalg, "svd", side_effect=self.failure), \
                patch.object(linalg, "svd", return_value=truncated), \
                self.assertRaises(np.linalg.LinAlgError):
            tree.svd(self.a)

    def test_empty_kernel(self):
        with patch.object(tree, "H", return_value=np.eye(45)):
            self.assertEqual(tree.ker(np.zeros(4)).shape, (45, 0))
            self.assertEqual(tree.bounds(np.zeros(4), 1), (0, 0., 0.))

    def test_no_child_columns(self):
        def symbol(k):
            return np.zeros((45, 45)) if np.all(k == 2) else np.eye(45)

        with patch.object(tree, "H", side_effect=symbol):
            self.assertEqual(tree.bounds(np.full(4, 2.), 1), (0, 0., 0.))

    def test_rank_cutoffs(self):
        a = np.eye(45)
        a[0, 0], a[1, 1] = 1e-9, 1e-8
        with patch.object(tree, "H", return_value=a):
            self.assertEqual(tree.ker(np.zeros(4)).shape, (45, 1))

    def test_restore_recursion_after_error(self):
        original = tree.cost
        with patch.object(tree, "bounds", side_effect=self.failure), \
                patch.object(tree, "Pool") as pool, \
                self.assertRaises(np.linalg.LinAlgError):
            pool.map.return_value = [None] * 16
            tree.par(np.zeros(4), 1, pool)
        self.assertIs(tree.cost, original)


if __name__ == "__main__":
    unittest.main()
