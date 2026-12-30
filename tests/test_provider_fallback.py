import unittest
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.workflow import plan_runtime,approval_gate,provider_plan
class ProviderTests(unittest.TestCase):
 def test_approval(self):
  self.assertEqual(approval_gate('deep','adaptive',True,False),'await-approval'); self.assertEqual(approval_gate('standard','adaptive',True,False),'proceed'); self.assertEqual(approval_gate('light','adaptive',False,False),'await-approval'); self.assertEqual(approval_gate('deep','interactive',True,False),'await-approval'); self.assertEqual(approval_gate('deep','autonomous',False,False,critical_blocker=True),'partial'); self.assertEqual(approval_gate('deep','adaptive',True,True),'proceed')
 def test_runtime(self):
  self.assertEqual(plan_runtime('auto',True),'multiagent'); self.assertEqual(plan_runtime('auto',False),'native'); self.assertEqual(plan_runtime('native',True),'native'); self.assertEqual(plan_runtime('multiagent',False),'blocked'); self.assertEqual(plan_runtime('auto',False,True),'blocked')
 def test_firecrawl_absent(self):
  x=provider_plan({'search':['native'],'fetch':['native']},'adaptive'); self.assertTrue(x['can_research']); self.assertTrue(x['suggest_firecrawl']); self.assertEqual(x['fetch'],'native')
 def test_declined_and_autonomous(self):
  caps={'search':['native'],'fetch':['native']}; self.assertFalse(provider_plan(caps,'adaptive',declined=True)['suggest_firecrawl']); self.assertFalse(provider_plan(caps,'autonomous')['suggest_firecrawl']); self.assertFalse(provider_plan(caps,'interactive',suggested=True)['suggest_firecrawl'])
 def test_composed_tools(self):
  x=provider_plan({'search':['native'],'fetch':['crawler']},'autonomous'); self.assertTrue(x['can_research']); self.assertEqual((x['search'],x['fetch']),('native','crawler'))
 def test_missing_fetch(self): self.assertFalse(provider_plan({'search':['native']},'adaptive')['can_research'])
 def test_optional_installed(self): self.assertFalse(provider_plan({'search':['native'],'fetch':['native','firecrawl']},'adaptive')['suggest_firecrawl'])
