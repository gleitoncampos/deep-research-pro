import unittest, copy
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.source_graph import validate_source_graph,independent_groups

def graph():
 return {'nodes':[{'id':'S1','canonical_url':'https://a.test/study','doi':'10.1/a','primary_origin_id':None,'source_group':'G1'},{'id':'S2','canonical_url':'https://b.test/story','doi':None,'primary_origin_id':'S1','source_group':'G1'},{'id':'S3','canonical_url':'https://c.test/story','doi':None,'primary_origin_id':'S1','source_group':'G1'},{'id':'S4','canonical_url':'https://d.test/item','doi':None,'primary_origin_id':None,'source_group':None}], 'edges':[{'from':'S2','to':'S1','relation':'derives_from'},{'from':'S3','to':'S1','relation':'republishes'}]}
class GraphTests(unittest.TestCase):
 def test_same_origin(self): self.assertEqual(independent_groups(['S1','S2','S3','S4'],graph()),{'G1'}); self.assertEqual(independent_groups(['S4'],graph()),set())
 def test_valid(self): self.assertEqual(validate_source_graph(graph(),[{'source_id':'S2','source_group':'G1'}]),[])
 def test_edges(self):
  g=graph(); g['edges'].append({'from':'S1','to':'S9','relation':'cites'}); self.assertIn('unknown-edge',validate_source_graph(g,[]))
 def test_group(self):
  g=graph(); g['nodes'][1]['source_group']='G2'; self.assertIn('inconsistent-group',validate_source_graph(g,[])); self.assertIn('inconsistent-group',validate_source_graph(graph(),[{'source_id':'S1','source_group':'G3'}]))
 def test_origin(self):
  g=graph(); g['nodes'][1]['primary_origin_id']='S2'; self.assertIn('invalid-origin',validate_source_graph(g,[]))
 def test_duplicate(self):
  g=graph(); g['nodes'].append(g['nodes'][0]); self.assertIn('duplicate-source',validate_source_graph(g,[])); self.assertIn('unknown-source',validate_source_graph(graph(),[{'source_id':'S99','source_group':None}]))
 def test_doi_not_merged(self):
  g=graph(); g['nodes'][3]['doi']='10.1/a'; self.assertEqual(independent_groups(['S4'],g),set())
 def test_origin_cycle(self):
  g=graph(); g['nodes'][0]['primary_origin_id']='S2'; self.assertIn('invalid-origin',validate_source_graph(g,[]))
