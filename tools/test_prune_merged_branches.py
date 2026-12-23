"""Check branch cleanup using mocked GitHub replies and an isolated bare remote."""
import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import prune_merged_branches as prune


class PruneTests(unittest.TestCase):
    def test_exact_heads_only(self):
        def ref(name, sha="a", repo=prune.REPO):
            return {"ref": name, "sha": sha * 40, "repo": {"full_name": repo}}

        ordinary = ["done", "base", "active", "ruleset", "moved", "fork", "closed"]
        branches = [{"name": n, "protected": n == "ruleset", "commit": {"sha": "a"*40}}
                    for n in [*ordinary, *prune.PROTECTED]]
        branches.extend([{"name": "stack", "commit": {"sha": "b"*40}},
                         {"name": "wrk/a4d-joint-nullspace-split", "commit": {"sha": "a"*40}}])
        heads = [ref(n) for n in ["done", "base", "active", "ruleset", *prune.PROTECTED]]
        heads.extend([ref("stack", "b"), ref("moved", "b"), ref("fork", repo="a/fork")])
        closed = [{"merged_at": "today", "head": h} for h in heads]
        closed.append({"merged_at": None, "head": ref("closed")})
        opened = [{"base": ref("base"), "head": ref("active")}]
        # stack merged elsewhere and has not reached main.
        with patch.object(prune, "request", return_value={"merge_base_commit": {"sha": "a"*40}}):
            self.assertEqual(prune.candidates(branches, closed, opened), {"done": "a"*40})
            with patch.object(prune, "paged", side_effect=[branches, closed, opened]), \
                    patch("sys.argv", ["prune", "--dry-run"]), \
                    patch.object(prune, "delete_exact") as write, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(prune.main(), 0)
                write.assert_not_called()

    def test_branch_advanced_after_review_aborts_batch(self):
        with tempfile.TemporaryDirectory() as td:
            src, dst = Path(td)/"src", Path(td)/"remote.git"

            def git(repo, *args):
                return subprocess.check_output(
                    ["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.org",
                     "-c", "commit.gpgSign=false", *args], text=True).strip()

            git(td, "init", "-q", str(src))
            git(td, "init", "-q", "--bare", str(dst))
            git(src, "commit", "-q", "--allow-empty", "-m", "before")
            oid = git(src, "rev-parse", "HEAD")
            git(src, "push", "-q", str(dst), "HEAD:refs/heads/a", "HEAD:refs/heads/b")
            git(src, "commit", "-q", "--allow-empty", "-m", "late work")
            git(src, "push", "-q", str(dst), "HEAD:refs/heads/b")
            saved = git(dst, "show-ref")

            def isolated(cmd, **kwargs):
                return subprocess.run(cmd, cwd=src, capture_output=True, **kwargs)

            with patch.object(prune, "REMOTE", str(dst)), patch.object(prune, "subprocess") as runner:
                runner.run.side_effect = isolated
                with self.assertRaises(subprocess.CalledProcessError):
                    prune.delete_exact({"a": oid, "b": oid})
                self.assertEqual(git(dst, "show-ref"), saved)
                prune.delete_exact({"a": oid})
                self.assertEqual(git(dst, "show-ref"), git(src, "rev-parse", "HEAD") + " refs/heads/b")


if __name__ == "__main__":
    unittest.main()
