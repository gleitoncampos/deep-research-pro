import unittest
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.budget_tracker import BudgetTracker,UsageLedger
class BudgetTests(unittest.TestCase):
 def test_reserve_release(self):
  b=BudgetTracker(20); self.assertTrue(b.reserve('a','collection','p',12)); self.assertFalse(b.reserve('b','collection','p',9)); b.settle('a',5); self.assertTrue(b.reserve('c','collection','p',15)); self.assertEqual(b.snapshot()['entries'][-1]['reserved'],15)
 def test_unknown(self):
  b=BudgetTracker(20); self.assertFalse(b.reserve('u','collection','p',None)); self.assertTrue(b.reserve('a','collection','p',20)); b.settle('a',None); self.assertIsNone(b.snapshot()['entries'][-1]['actual']); self.assertFalse(b.reserve('b','collection','p',1))
 def test_incident(self):
  b=BudgetTracker(20); b.reserve('a','collection','p',2); b.settle('a',3); self.assertTrue(b.snapshot()['blocked']); self.assertFalse(b.reserve('b','collection','p',1))
 def test_invalid(self):
  b=BudgetTracker(20); b.reserve('a','collection','p',1)
  with self.assertRaises(ValueError): b.reserve('a','collection','p',1)
  with self.assertRaises(ValueError): b.reserve('b','collection','p',-1)
  with self.assertRaises(ValueError): b.settle('a',-1)
  b.settle('a',0); self.assertEqual(b.snapshot()['entries'][0]['actual'],0)
  with self.assertRaises(ValueError): b.settle('a',1)
 def test_separate(self):
  a=BudgetTracker(3,'tokens'); b=BudgetTracker(1,'credits'); a.reserve('a','collection','p1',3); self.assertTrue(b.reserve('b','collection','p2',1)); self.assertNotEqual(a.snapshot()['unit'],b.snapshot()['unit'])
 def test_provider_isolation(self):
  b=BudgetTracker(20,'credits',provider='A'); self.assertFalse(b.reserve('a','collection','B',2)); self.assertTrue(b.reserve('b','collection','A',2))
 def test_unknown_observation(self):
  b=UsageLedger('native','calls'); b.record('a','collection',None); self.assertIsNone(b.snapshot()['entries'][0]['actual']); self.assertIsNone(b.snapshot()['limit']); self.assertIsNone(b.snapshot()['entries'][0]['reserved'])
 def test_snapshot_copy(self):
  b=BudgetTracker(20); b.reserve('a','collection','p',1); x=b.snapshot(); x['entries'][0]['reserved']=999; self.assertEqual(b.snapshot()['entries'][0]['reserved'],1)
