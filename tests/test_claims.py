import unittest,copy
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.validate_claims import validate_claims
from scripts.source_graph import validate_source_graph,independent_groups
E=[{'id':'E1','kind':'evidence','source_id':'S1','source_group':'G1'},{'id':'E2','kind':'conflict','source_id':'S2','source_group':'G2'}]
def claim(**changes):
 c=dict(id='C1',statement='A qualified finding',section_id='SEC1',evidence_for=['E1'],evidence_against=['E2'],assessment='partially_supported',rationale='Opposing evidence narrows the scope.',confidence='medium',temporal_scope='2026',verified_at='2026-12-09',presentation='qualified',semantic_review='qualified'); c.update(changes); return c
class ClaimsTests(unittest.TestCase):
 def errors(self,c): return validate_claims([c],E,['SEC1'])
 def test_valid(self): self.assertEqual(self.errors(claim()),[])
 def test_duplicate(self): self.assertIn('duplicate-claim',validate_claims([claim(),claim()],E,['SEC1']))
 def test_invalid(self): self.assertIn('invalid-assessment',self.errors(claim(assessment='maybe'))); self.assertIn('unknown-section',self.errors(claim(section_id='unknown'))); self.assertIn('unknown-evidence',self.errors(claim(evidence_against=['E999'])))
 def test_review(self): self.assertIn('missing-review',self.errors(claim(semantic_review='pending'))); self.assertIn('unsupported-factual-claim',self.errors(claim(assessment='supported',presentation='fact',semantic_review='rejected')))
 def test_unsupported(self):
  for status in ('unsupported','unverified','overstated','stale_or_superseded','ambiguous','reasonable_inference'):
   self.assertIn('unsupported-factual-claim',self.errors(claim(assessment=status,presentation='fact',semantic_review='supported')))
 def test_inference(self): self.assertEqual(self.errors(claim(assessment='reasonable_inference',presentation='inference',semantic_review='qualified')),[])
 def test_missing_reason(self): self.assertIn('missing-rationale',self.errors(claim(rationale='')))
 def test_definitive(self): self.assertEqual(self.errors(claim(assessment='supported',presentation='fact',semantic_review='supported',evidence_against=[],rationale='Definitive primary document.')),[])
 def test_no_evidence(self): self.assertIn('unsupported-factual-claim',self.errors(claim(assessment='supported',presentation='fact',semantic_review='supported',evidence_for=[])))
 def test_omission(self): self.assertEqual(self.errors(claim(assessment='unsupported',presentation='omitted',semantic_review='rejected',evidence_for=[])),[])
 def test_qualified_unsupported(self): self.assertIn('unsupported-factual-claim',self.errors(claim(assessment='unverified',presentation='qualified')))
