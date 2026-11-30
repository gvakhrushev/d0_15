#!/usr/bin/env python3
"""Regression test for cumulative PR proof-build selection."""
from pathlib import Path
import subprocess
import tempfile
import unittest

import lean_build_scope


class LeanBuildScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='d0-lean-scope-')
        self.addCleanup(self.temp.cleanup)
        self.repo=Path(self.temp.name)
        self.git('init','-q')
        self.git('config','user.name','D0 test')
        self.git('config','user.email','d0-test@example.invalid')
        (self.repo/'03_FORMALIZATION').mkdir()
        (self.repo/'03_FORMALIZATION'/'Owner.lean').write_text('theorem owner : True := by trivial\n')
        (self.repo/'README.md').write_text('base\n')
        self.git('add','.')
        self.git('commit','-qm','base')
        self.base=self.git('rev-parse','HEAD')
        (self.repo/'03_FORMALIZATION'/'Owner.lean').write_text('theorem owner : True := by simp\n')
        self.git('add','.')
        self.git('commit','-qm','proof change')
        self.proof=self.git('rev-parse','HEAD')
        (self.repo/'README.md').write_text('documentation only\n')
        self.git('add','.')
        self.git('commit','-qm','later documentation change')
        self.head=self.git('rev-parse','HEAD')

    def git(self,*args):
        return subprocess.check_output(['git','-C',str(self.repo),*args],stderr=subprocess.PIPE).decode().strip()

    def test_cumulative_change_survives_later_documentation_commit(self):
        self.assertTrue(lean_build_scope.changed(self.repo,self.base,self.head,['03_FORMALIZATION']))
        self.assertFalse(lean_build_scope.changed(self.repo,self.proof,self.head,['03_FORMALIZATION']))

    def test_untracked_edits_do_not_change_commit_selection(self):
        (self.repo/'03_FORMALIZATION'/'untracked.lean').write_text('untracked')
        self.assertFalse(lean_build_scope.changed(self.repo,self.proof,self.head,['03_FORMALIZATION']))

    def test_invalid_base_is_an_error_not_a_skip(self):
        with self.assertRaises(RuntimeError):
            lean_build_scope.changed(self.repo,'not-a-git-ref',self.head,['03_FORMALIZATION'])


if __name__=='__main__':
    unittest.main()
