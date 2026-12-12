#!/usr/bin/env python3
"""Exact and mutation-isolation controls for the immutable F4 replay cache."""
from pathlib import Path
import unittest

import replay_f4_cached as cache

ROOT=Path(__file__).resolve().parents[1]
OWNER=ROOT/cache.OWNER_RELATIVE


class F4CachedReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=OWNER.read_bytes()
        cls.original={'__name__':'f4_original'}
        cls.cached={'__name__':'f4_cached'}
        for env,optimized in ((cls.original,False),(cls.cached,True)):
            tree=cache.owner_tree(cls.source,str(OWNER),optimized=optimized,prefix=True)
            exec(compile(tree,str(OWNER),'exec'),env)

    def test_pin_rejects_changed_owner(self):
        with self.assertRaises(ValueError):
            cache.owner_tree(self.source+b'\n',str(OWNER),optimized=True)

    def test_local_matrix_keys_and_mutation_isolation(self):
        a=self.original;b=self.cached
        x=a['ORIGIN'];links=a['two_link_links']();bf=a['zero_bfield']()
        edges=((x,0),(a['site_add'](x,0),1),(x,1),(a['site_add'](x,1),0))
        for edge in edges:
            changed=dict(links);changed[edge]=2*links[edge]
            want=a['plaquette'](changed,x,0,1)
            got=b['plaquette'](changed,x,0,1)
            self.assertEqual(got,want)
            try:
                got[0,0]+=1
            except TypeError:
                pass  # SymPy may return an immutable matrix.
            self.assertEqual(b['plaquette'](changed,x,0,1),want)
            bchanged={k:v.copy() for k,v in bf.items()}
            bchanged[edge][0]=1
            expected=a['based_holonomy'](changed,bchanged,x,0,1)
            actual=b['based_holonomy'](changed,bchanged,x,0,1)
            self.assertEqual(actual,expected)
            try:
                actual[0][0,0]+=1
            except TypeError:
                pass
            self.assertEqual(b['based_holonomy'](changed,bchanged,x,0,1),expected)

    def test_residual_and_four_channel_exact_values(self):
        a=self.original;b=self.cached
        x=a['ORIGIN'];links=a['two_link_links']();bf=a['zero_bfield']()
        bf[(x,0)][0]=1
        p1,t1=a['based_holonomy'](links,bf,x,0,1)
        p2,t2=a['based_holonomy'](links,bf,x,0,2)
        expected=a['joint_residual'](p1,t1,p2,t2)
        actual=b['joint_residual'](p1,t1,p2,t2)
        self.assertEqual(actual,expected)
        try:
            actual[0]+=1
        except TypeError:
            pass
        self.assertEqual(b['joint_residual'](p1,t1,p2,t2),expected)
        self.assertEqual(b['four_channel_I'](links,bf),a['four_channel_I'](links,bf))
        self.assertEqual(b['four_channel_I'](links,bf),a['four_channel_I'](links,bf))
        bf[(x,0)][1]=2
        self.assertEqual(b['four_channel_I'](links,bf),a['four_channel_I'](links,bf))


if __name__=='__main__':
    unittest.main()
