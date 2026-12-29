"""Exercise the PR size boundary and the historical copy policy."""
from pathlib import PurePosixPath as Path
import unittest

from check_tree_budget import check, LIMIT


class TreeBudgetTests(unittest.TestCase):
    def test_net_size_includes_removed_bytes_and_counts_copies(self):
        base = {Path("old"): 10}
        head = {Path("a"): LIMIT // 2 + 5, Path("b"): LIMIT // 2 + 5}
        check(base, head)
        with self.assertRaisesRegex(SystemExit, "20 MiB"):
            check(base, {**head, Path("extra"): 1})

    def test_deleting_an_archive_does_not_authorize_a_new_snapshot(self):
        for name in ("90_ARCHIVE/a/snapshots/doc", "90_ARCHIVE/b/data.gzchunk",
                     "02_REGISTRY/draft/BOOK_03_ACTION.md"):
            with self.subTest(path=name), self.assertRaises(SystemExit):
                check({Path("removed"): LIMIT}, {Path(name): 1})

    def test_canonical_book_and_existing_pinned_input(self):
        old = Path("02_REGISTRY/sources/BOOK_03_ACTION.md")
        check({old: 1}, {old: 1, Path("01_BOOKS/BOOK_03_ACTION.md"): 100})


if __name__ == "__main__":
    unittest.main()
