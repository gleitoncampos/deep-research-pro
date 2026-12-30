import unittest
import skill_path  # noqa: F401  (adds the skill package to sys.path)
from scripts.deduplicate import canonicalize_url,deduplicate_urls
class DedupTests(unittest.TestCase):
 def test_tracking(self): self.assertEqual(canonicalize_url('HTTPS://Example.COM:443/a?utm_source=x&id=2#z'),'https://example.com/a?id=2')
 def test_semantics(self):
  self.assertNotEqual(canonicalize_url('https://x.test/a?id=1'),canonicalize_url('https://x.test/a?id=2')); self.assertEqual(canonicalize_url('https://x.test/a?a=1&a=2&gclid=z&Q=%2f+%20'),'https://x.test/a?a=1&a=2&Q=%2f+%20'); self.assertNotEqual(canonicalize_url('http://x.test/a'),canonicalize_url('https://x.test/a'))
 def test_invalid(self):
  for url in ('file:///x','https:///x','https://x.test:bad','https://user:secret@x.test','https://x.test/a\n'):
   with self.subTest(url=url),self.assertRaises(ValueError):canonicalize_url(url)
 def test_order(self): self.assertEqual(deduplicate_urls(['https://x.test/a?utm_source=z','https://y.test/a','https://x.test/a']),['https://x.test/a','https://y.test/a'])
 def test_ipv6(self): self.assertEqual(canonicalize_url('http://[2001:db8::1]:80/a'),'http://[2001:db8::1]/a')
