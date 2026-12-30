import unittest
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.verify_citations import verify_excerpt
from scripts.validate_report import validate_report
from test_validate_report import evidence,coverage,REPORT
from test_claims import claim
class CitationTests(unittest.TestCase):
 def test_exact(self): self.assertEqual(verify_excerpt('Exact passage','An Exact passage appears'),'exact')
 def test_whitespace(self): self.assertEqual(verify_excerpt('alpha beta','alpha\n\t beta'),'normalized')
 def test_unicode(self): self.assertEqual(verify_excerpt('café','cafe\u0301'),'normalized')
 def test_no_match(self): self.assertEqual(verify_excerpt('invented','actual text'),'not_found'); self.assertEqual(verify_excerpt('ALPHA','alpha'),'not_found')
 def test_empty_unavailable(self): self.assertEqual(verify_excerpt('', 'text'),'not_found'); self.assertEqual(verify_excerpt('  ','text'),'not_found'); self.assertEqual(verify_excerpt('text',None),'unavailable')
 def test_rejected_semantic(self):
  ev=[evidence()]; graph={'nodes':[dict(id='S1',canonical_url=ev[0]['url'],primary_origin_id=None,source_group='G1')],'edges':[]}; c=claim(assessment='supported',semantic_review='rejected',presentation='fact',evidence_against=[]); r=REPORT.replace('Measured finding. [E1]','Inverted conclusion. [C1] [E1]'); self.assertEqual(verify_excerpt(ev[0]['excerpt'],'Original: Measured finding.'),'exact'); self.assertIn('unsupported-factual-claim',validate_report(r,[coverage()],ev,['SEC1'],claims=[c],graph=graph,require_revision2=True))
 def test_required_records(self): self.assertIn('missing-review',validate_report(REPORT,[coverage()],[evidence()],['SEC1'],require_revision2=True))
 def test_claim_link(self):
  e=evidence(); g={'nodes':[dict(id='S1',canonical_url=e['url'],primary_origin_id=None,source_group='G1')],'edges':[]}; c=claim(assessment='supported',semantic_review='supported',presentation='fact',evidence_against=[]); self.assertIn('uncited-claim',validate_report(REPORT,[coverage()],[e],['SEC1'],claims=[c],graph=g,require_revision2=True)); self.assertEqual(validate_report(REPORT.replace('Measured finding. [E1]','Measured finding. [C1] [E1]'),[coverage()],[e],['SEC1'],claims=[c],graph=g,require_revision2=True),[])
