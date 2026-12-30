import unittest,copy
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.incremental import build_update_state,validate_update
class IncrementalTests(unittest.TestCase):
 def setUp(self):
  self.old=dict(run_id='run1',previous_run_id=None,schema_version='4.0.0',question='Question',profile='standard',type='general',approval='adaptive',runtime='native',completed_sections=['A','B'],pending_sections=[],capability_snapshot=[],updated_at='2026-01-01',change_log={})
 def test_reopen_and_preserve(self):
  before=copy.deepcopy(self.old); x=build_update_state(self.old,'run2','2026-12-09',['C1'],['A'],['S2'],['S3']); self.assertEqual(self.old,before); self.assertEqual(x['previous_run_id'],'run1'); self.assertEqual(x['completed_sections'],['B']); self.assertEqual(x['pending_sections'],['A']); self.assertEqual(x['change_log']['changed_claim_ids'],['C1']); self.assertEqual(validate_update(self.old,x,['C1'],['S1','S2'],['S1','S2','S3']),[])
 def test_missing_snapshot(self):
  with self.assertRaises(ValueError): build_update_state(None,'run2','2026-12-09',[],[],[],[])
 def test_same_id(self):
  with self.assertRaises(ValueError): build_update_state(self.old,'run1','2026-12-09',[],[],[],[])
 def test_unknown_sections(self):
  with self.assertRaises(ValueError): build_update_state(self.old,'run2','2026-12-09',[],['Z'],[],[])
 def test_unknown_sources(self):
  x=build_update_state(self.old,'run2','2026-12-09',['C9'],['A'],['S9'],['S2']); e=validate_update(self.old,x,['C1'],['S1','S2'],['S1','S2','S3']); self.assertIn('unknown-claim',e); self.assertIn('unknown-reused-source',e); self.assertIn('invalid-new-source',e)
 def test_history_not_removed(self):
  x=build_update_state(self.old,'run2','2026-12-09',['C1'],['A'],['S2'],['S3']); self.assertIn('lost-source-history',validate_update(self.old,x,['C1'],['S1','S2'],['S2','S3']))
