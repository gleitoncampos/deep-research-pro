"""Offline integration and artifact contracts; no live search or agent dispatch."""
import copy, json, re, unittest
from pathlib import Path
import skill_path
from scripts.workflow import config, parse_options, approval_gate, plan_runtime, provider_plan
from scripts.budget_tracker import BudgetTracker, UsageLedger
from scripts.validate_report import validate_report
from scripts.source_graph import independent_groups
from scripts.verify_citations import verify_excerpt
from scripts.incremental import build_update_state, validate_update
from test_claims import claim
from test_validate_report import evidence, coverage, REPORT
ROOT=Path(__file__).resolve().parents[1]
SKILL=skill_path.SKILL

class IntegrationTests(unittest.TestCase):
 def test_declared_paths_exist(self):
  for path,base in [(SKILL/'SKILL.md',SKILL),(ROOT/'README.md',ROOT)]:
   for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
    if '://' in link or link.startswith('#'): continue
    with self.subTest(path=path.name,link=link):
     dest=(path.parent/link.split('#',1)[0]).resolve()
     self.assertTrue(dest.is_relative_to(base)); self.assertTrue(dest.is_file(),str(dest))
 def test_installable_package_is_self_contained(self):
  # Installers copy the directory holding SKILL.md; a root SKILL.md would ship benchmarks and grader keys (#48).
  self.assertEqual(sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('SKILL.md') if '.git' not in p.parts),['skills/deep-research-pro/SKILL.md'])
  files=[p for p in SKILL.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
  self.assertEqual([p.name for p in files if p.name.startswith('grader-') or 'benchmarks' in p.parts or 'tests' in p.parts],[])
  self.assertEqual((SKILL/'LICENSE').read_bytes(),(ROOT/'LICENSE').read_bytes())
  for path in SKILL.rglob('*.md'):
   for link in re.findall(r'\]\(([^)\s]+)\)',path.read_text()):
    if '://' in link or link.startswith('#'): continue
    with self.subTest(path=str(path.relative_to(SKILL)),link=link):
     self.assertTrue((path.parent/link.split('#',1)[0]).resolve().is_relative_to(SKILL))
 def test_templates_parse(self):
  lists={'claims','coverage-map','evidence','hypotheses','screening-log','search-log'}
  objects={'cost-ledger','research-state','source-graph'}
  self.assertEqual({p.stem for p in (SKILL/'templates').glob('*.json')},lists|objects)
  for p in (SKILL/'templates').glob('*.json'):
   x=json.loads(p.read_text()); self.assertIsInstance(x,list if p.stem in lists else dict)
  state=json.loads((SKILL/'templates/research-state.json').read_text()); self.assertEqual(state['schema_version'],'4.0.0')
 def test_rubric(self):
  r=json.loads((ROOT/'benchmarks/corpus/rubric.json').read_text()); self.assertEqual(list(r['weights'].values()),[25,20,15,15,10,10,5]); self.assertEqual(sum(r['weights'].values()),100); self.assertEqual(len(r['critical_failures']),4); self.assertEqual(len(r['benchmark_tasks']),4)
 def test_light_definitive_source(self):
  o=parse_options('light fact-check'); self.assertEqual(approval_gate(o['profile'],o['approval'],True,False),'proceed'); self.assertEqual(plan_runtime('auto',False),'native'); self.assertTrue(provider_plan({'search':['native'],'fetch':['native']},'adaptive',declined=True)['can_research']); self.assertFalse(provider_plan({'search':['native'],'fetch':['native']},'adaptive',declined=True)['suggest_firecrawl']);
  ledger=BudgetTracker(config()['providers']['firecrawl']['profile_limits']['light']); self.assertTrue(ledger.reserve('fixture','collection','firecrawl',20)); self.assertFalse(ledger.reserve('excess','collection','firecrawl',1)); ledger.settle('fixture',None); self.assertIsNone(ledger.snapshot()['entries'][0]['actual'])
  ev=[evidence()]; g={'nodes':[dict(id='S1',canonical_url=ev[0]['url'],primary_origin_id=None,source_group='G1')],'edges':[]}; c=claim(assessment='supported',semantic_review='supported',presentation='fact',evidence_against=[],rationale='Synthetic definitive primary document.'); r=REPORT.replace('Measured finding. [E1]','Measured finding. [C1] [E1]'); self.assertEqual(verify_excerpt(ev[0]['excerpt'],'Measured finding.'),'exact'); self.assertEqual(validate_report(r,[coverage()],ev,['SEC1'],claims=[c],graph=g,require_revision2=True),[])
 def test_standard_dependence_and_conflict(self):
  self.assertEqual(approval_gate('standard','adaptive',True,False),'proceed'); self.assertEqual(config()['profiles']['standard']['correction_rounds'],2)
  ev=[evidence(),evidence(id='E2',kind='conflict',source_id='S3',source_group='G2',url='https://independent.test/study')]; g={'nodes':[dict(id='S1',canonical_url=ev[0]['url'],primary_origin_id=None,source_group='G1'),dict(id='S2',canonical_url='https://secondary.test/article',primary_origin_id='S1',source_group='G1'),dict(id='S3',canonical_url=ev[1]['url'],primary_origin_id=None,source_group='G2')],'edges':[{'from':'S2','to':'S1','relation':'derives_from'}]}; self.assertEqual(independent_groups(['S1','S2','S3'],g),{'G1','G2'})
  c=claim(); r=REPORT.replace('Measured finding. [E1]','Qualified finding. [C1] [E1]').replace('None identified.','Opposing evidence [E2].'); self.assertEqual(validate_report(r,[coverage()],ev,['SEC1'],claims=[c],graph=g,require_revision2=True),[]); self.assertIn('missing-conflict',validate_report(r.replace('Opposing evidence [E2].','None.'),[coverage()],ev,['SEC1'],claims=[c],graph=g,require_revision2=True))
 def test_deep_approval_and_partial(self):
  self.assertEqual(approval_gate('deep','adaptive',True,False),'await-approval'); self.assertEqual(approval_gate('deep','adaptive',True,True),'proceed'); self.assertEqual(plan_runtime('auto',False),'native'); self.assertEqual(plan_runtime('auto',True),'multiagent'); self.assertEqual(plan_runtime('multiagent',False),'blocked'); self.assertEqual(config()['profiles']['deep']['correction_rounds'],3)
  u=UsageLedger('native','calls'); u.record('1','collection',None); self.assertEqual(u.snapshot()['entries'][0]['status'],'unknown')
  self.assertIn('missing-section',validate_report(REPORT,[coverage()],[evidence()],['SEC1','SEC2'])); self.assertIn('unknown-citation',validate_report(REPORT+'\n[E999]',[coverage()],[evidence()],['SEC1']))
 def test_omitted_claim_not_in_body(self):
  ev=[evidence()]; c=claim(assessment='unsupported',semantic_review='rejected',presentation='omitted',evidence_for=[],evidence_against=[]); r=REPORT.replace('Measured finding. [E1]','Unsupported fact [C1] [E1]'); self.assertIn('omitted-claim-present',validate_report(r,[coverage()],ev,['SEC1'],claims=[c]))
 def test_reused_source_history(self):
  prev={'run_id':'old','completed_sections':['SEC1','SEC2'],'pending_sections':[]}; frozen=copy.deepcopy(prev); curr=build_update_state(prev,'new','2026-12-09',['C1'],['SEC1'],['S1'],['S2']); self.assertEqual(prev,frozen); self.assertEqual(curr['completed_sections'],['SEC2']); self.assertEqual(validate_update(prev,curr,['C1'],['S1'],['S1','S2']),[])
