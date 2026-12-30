import unittest, copy
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.validate_report import validate_report

def evidence(**kw):
 e=dict(id='E1',claim='Measured finding',url='https://source.test/study',title='Synthetic study',published_at='2026-01-01',accessed_at='2026-12-09',event_date=None,excerpt='Measured finding.',kind='evidence',source_group='G1',limitations='',source_id='S1',locator='p. 1'); e.update(kw); return e

def coverage(**kw):
 c=dict(section_id='SEC1',thread_id='T1',owner='native:collection',note_path='research_notes/T1.md',status='supported',evidence_ids=['E1'],limitation=''); c.update(kw); return c
REPORT='# Report\n## [SEC1] Findings\nMeasured finding. [E1]\n## Conflitos\nNone identified.\n## Limitações\nScope limited.\n## Fontes\n[E1] https://source.test/study\n'
class ReportTests(unittest.TestCase):
 def check(self,r=REPORT,c=None,e=None,s=None,**kw): return validate_report(r,[coverage()] if c is None else c,[evidence()] if e is None else e,['SEC1'] if s is None else s,**kw)
 def test_valid(self): self.assertEqual(self.check(),[])
 def test_missing_section(self): self.assertIn('missing-section',self.check(c=[])); self.assertIn('missing-section',self.check(r=REPORT.replace('## [SEC1] Findings','## Findings')))
 def test_duplicate_section(self): self.assertIn('duplicate-section',self.check(c=[coverage(),coverage()])); self.assertIn('duplicate-section',self.check(r=REPORT+'\n## [SEC1] Again\n'))
 def test_pending(self): self.assertIn('pending-section',self.check(c=[coverage(status='pending')]))
 def test_missing_evidence(self): self.assertIn('missing-evidence',self.check(c=[coverage(evidence_ids=[])])); self.assertIn('missing-evidence',self.check(e=[evidence(kind='unknown')])); self.assertIn('missing-evidence',self.check(c=[coverage(evidence_ids=['E1','E999'])]))
 def test_unknown_citation(self): self.assertIn('unknown-citation',self.check(r=REPORT.replace('Measured finding. [E1]','Measured finding. [E999]')))
 def test_bibliography_only(self): self.assertIn('uncited-evidence',self.check(r=REPORT.replace('Measured finding. [E1]','Measured finding.')))
 def test_limited(self):
  self.assertIn('missing-limitation',self.check(c=[coverage(status='limited',limitation='')])); self.assertIn('missing-limitation',self.check(r=REPORT.replace('## Limitações','## Other'),c=[coverage(status='limited',limitation='No access')]))
  self.assertEqual(self.check(r=REPORT.replace('Scope limited.','SEC1: No access.'),c=[coverage(status='limited',limitation='No access')]),[])
 def test_conflict(self):
  ev=[evidence(),evidence(id='E2',kind='conflict')]; self.assertIn('missing-conflict',self.check(e=ev)); self.assertEqual(self.check(r=REPORT.replace('None identified.','Contrary finding. [E2]'),e=ev),[])
 def test_invalid_evidence(self): self.assertIn('invalid-evidence',self.check(e=[evidence(url='file:///a')])); self.assertIn('invalid-evidence',self.check(e=[evidence(title='')]))
 def test_duplicate_evidence(self): self.assertIn('duplicate-evidence',self.check(e=[evidence(),evidence()]))
 def test_section_specific_citation(self): self.assertIn('uncited-evidence',self.check(r=REPORT.replace('Measured finding. [E1]','Measured finding.').replace('None identified.','Other [E1]')))
