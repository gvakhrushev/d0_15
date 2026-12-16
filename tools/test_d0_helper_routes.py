import copy
import unittest

from d0_helper_routes import assign


def task(name, path=None, **changes):
    row = dict(id=name, owner="source", needs=[], depends=[], paths=[] if path is None else [path],
               key=name, priority=1, role="proof", cost=1)
    row.update(changes)
    return row


class HelperRoutesTests(unittest.TestCase):
    def test_exact_batch_beats_greedy_and_respects_subtrees(self):
        rows = [task("root", "work/", priority=7),
                task("a", "./work/a.lean", priority=5),
                task("b", "work//docs/b.md", priority=4),
                task("c", "work/docs/", priority=1)]
        self.assertEqual([row["id"] for row in assign(rows, ["w1", "w2"])], ["a", "b"])

    def test_busy_and_global_semantic_conflicts(self):
        busy = [task("a", "dir/module/", worker="w1"), task("b", "src/f", worker="external")]
        rows = [task("a"), task("c", "dir/module/f"), task("d", "src"),
                task("e", key="a", owner="other"), task("f", "dir/modules"),
                task("g", "src/f"), task("h", key="f", owner="other", priority=0)]
        self.assertEqual(assign(rows, ["w3", "w2", "w1"], iter(busy)),
                         [dict(rows[4], worker="w2")])

    def test_complementary_roles_and_cost(self):
        rows = [task("a"), task("b"), task("c", role="map", cost=3),
                task("d", role="map", cost=2)]
        result = assign(rows, ["w1", "w2"])
        self.assertEqual([row["id"] for row in result], ["a", "d"])
        self.assertEqual(assign(rows, ["w1", "w2"], [dict(rows[0], worker="w1")]),
                         [dict(rows[3], worker="w2")])

    def test_deterministic_nonmutating_and_no_slots(self):
        rows = [task("b", needs=["ready"]), task("a", depends=["done"]),
                task("c", priority=3)]
        before = copy.deepcopy(rows)
        self.assertEqual(assign(rows, ["z", "a"]), assign(reversed(rows), ["a", "z"]))
        self.assertEqual(assign(rows, ["z", "a"]),
                         [dict(rows[2], worker="a"), dict(rows[1], worker="z")])
        self.assertEqual(rows, before)
        self.assertEqual(assign(rows, []), [])
        self.assertEqual(assign([], ["worker"]), [])

    def test_bad_path(self):
        for name in ("", " ", ".", "./", "../outside", "/abs", "dir\\file", "src/../x",
                     ".git", "./.git/config", ".GIT/refs", "nested/.git/", "s/\x00file", "NUL"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    assign([task("a", name)], ["worker"])
                with self.assertRaises(ValueError):
                    assign([], ["w"], [task("b", name, worker="b")])

    def test_aliases_canonicalized_on_input_and_output(self):
        rows = [task("a", "./work/./src//code"), task("b", "work/src/code"),
                task("c", "work/src/./code/sub"), task("d", ".github/workflows/")]
        selected = assign(rows, list("abcd"))
        self.assertEqual([r["paths"] for r in selected], [["work/src/code"], [".github/workflows/"]])
        self.assertEqual(assign(rows, list("abcd"), [task("e", "work/./src/", worker="w")]),
                         [dict(rows[3], worker="a")])

    def test_twenty_rows_with_overlapping_outputs(self):
        rows = [task(f"{i:02}", f"out/{i}/") for i in range(10)]
        rows += [task(f"{10+i:02}", f"out/{i}/./f", role="verification") for i in range(10)]
        for size in (5, 10, 15, 20):
            workers = [f"worker-{i}" for i in range(size)]
            result = assign(rows, workers)
            self.assertEqual(len(result), min(size, 10))
            self.assertEqual({r["role"] for r in result}, {"proof", "verification"})
            self.assertEqual(len({r["paths"][0].split("/")[1] for r in result}), len(result))
            self.assertEqual(assign(reversed(rows), reversed(workers)), result)


if __name__ == "__main__":
    unittest.main()
