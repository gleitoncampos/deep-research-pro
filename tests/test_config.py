import json, re, unittest
from pathlib import Path
from scripts.workflow import parse_options
ROOT=Path(__file__).resolve().parents[1]
class ConfigTests(unittest.TestCase):
 def test_defaults_and_profiles(self):
  c=json.loads((ROOT/'config.json').read_text()); self.assertEqual(c['version'],'4.0.0'); self.assertEqual(c['defaults'],dict(profile='standard',approval='adaptive',runtime='auto',type='auto')); self.assertEqual(set(c['profiles']),{'light','standard','deep'}); self.assertEqual(set(c['types']),{'auto','general','comparative','scientific','systematic-review','fact-check','audit','update'})
  for name,expected in zip(('light','standard','deep'),[(1,1,5,8,1),(2,3,10,20,2),(4,8,20,None,3)]):
   p=c['profiles'][name]; self.assertEqual(tuple(p[k] for k in ('researchers_min','researchers_max','sources_min','sources_max','correction_rounds')),expected); self.assertNotIn('firecrawl_credits',p)
  self.assertEqual(c['providers']['firecrawl']['profile_limits'],{'light':20,'standard':50,'deep':100}); self.assertFalse(c['providers']['firecrawl']['required'])
 def test_weights(self):
  c=json.loads((ROOT/'config.json').read_text()); self.assertEqual(c['phase_weights'],dict(reconnaissance=15,collection=50,counterevidence=20,reserve=15))
 def test_profiles_hold_no_provider_specific_cost(self):
  c=json.loads((ROOT/'config.json').read_text()); names=set(c['providers'])|({p.stem for p in (ROOT/'providers').glob('*.md')}-{'capability-contract','generic-provider'})|{'openai','anthropic','exa','tavily','serpapi'}
  texts=[json.dumps(c['profiles'])]+[(ROOT/'profiles'/f'{p}.md').read_text() for p in ('light','standard','deep')]
  for text in texts:
   self.assertNotIn('$',text)
   for word in sorted(names|{'usd','price','prices','pricing','credit','credits'}):
    with self.subTest(word=word):self.assertIsNone(re.search(rf'\b{re.escape(word)}\b',text,re.I))
 def test_standard_documents_expansion_and_stopping(self):
  s=(ROOT/'profiles'/'standard.md').read_text(); self.assertIn('Collect past the source goal only while a material claim stays neither supported nor qualified, or a coverage section stays pending; record each trigger.',s); self.assertIn('budget and correction rounds stay the hard caps.',s)
 def test_entrypoint(self):
  s=(ROOT/'SKILL.md').read_text(); self.assertTrue(s.startswith('---\nname: deep-research-pro\n')); self.assertTrue(all((ROOT/'profiles'/f'{p}.md').is_file() for p in ('light','standard','deep')))
 def test_parser_order(self):
  self.assertEqual(parse_options('deep scientific autonomous'),parse_options('autonomous deep scientific')); self.assertEqual(parse_options('')['profile'],'standard'); self.assertEqual(parse_options('native deep')['runtime'],'native')
 def test_parser_conflicts(self):
  for s in ('light deep','deep deep','not-a-type','general audit','native multiagent','interactive autonomous'):
   with self.subTest(s=s),self.assertRaises(ValueError):parse_options(s)
