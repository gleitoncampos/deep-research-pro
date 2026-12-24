from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "benchmarks/corpus"
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SHA256 = re.compile(r"`[0-9a-f]{64}`")
COMMIT_PIN = re.compile(r"\]\(https://[^)]*/[0-9a-f]{40}/")


def heading_slug(text: str) -> str:
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def anchors(path: Path) -> set[str]:
    found, seen, fenced = set(), {}, False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and (match := re.match(r"#{1,6} (.+)", line)):
            slug = heading_slug(match.group(1))
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            found.add(slug if count == 0 else f"{slug}-{count}")
    return found


def packets() -> list[Path]:
    return sorted(path for path in CORPUS.glob("c[0-9][0-9]/v[0-9]*") if path.is_dir())


class CorpusPacketTests(unittest.TestCase):
    def test_relative_links_and_anchors_resolve(self):
        broken = []
        for source in sorted(CORPUS.rglob("*.md")):
            for target in LINK.findall(source.read_text(encoding="utf-8")):
                if re.match(r"[a-z]+:", target):
                    continue
                file_part, _, anchor = target.partition("#")
                destination = (source.parent / file_part).resolve() if file_part else source
                if not destination.is_file():
                    broken.append(f"{source.relative_to(ROOT)}: {target}")
                elif anchor and destination.suffix == ".md" and anchor not in anchors(destination):
                    broken.append(f"{source.relative_to(ROOT)}: {target}")
        self.assertEqual(broken, [])

    def test_contestant_never_links_grader_key(self):
        leaks = [
            str(path.relative_to(ROOT))
            for path in sorted(CORPUS.glob("*/*/contestant/**/*"))
            if path.is_file() and "grader-" in path.read_text(encoding="utf-8")
        ]
        self.assertEqual(leaks, [])

    def test_external_sources_are_pinned_by_commit_or_sha256(self):
        # A line citing an external source needs a commit-pinned link on the same line,
        # unless the packet's grader key records snapshot checksums.
        unpinned = []
        for packet in packets():
            key = packet / "grader-key.md"
            if not key.is_file() or SHA256.search(key.read_text(encoding="utf-8")):
                continue
            for path in sorted(packet.rglob("*.md")):
                for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if "](http" in line and not COMMIT_PIN.search(line):
                        unpinned.append(f"{path.relative_to(ROOT)}:{number}")
        self.assertEqual(unpinned, [])

    def test_every_packet_is_listed_in_cases(self):
        cases = (CORPUS / "cases.md").read_text(encoding="utf-8")
        unlisted = [
            str(packet.relative_to(CORPUS))
            for packet in packets()
            if f"]({packet.relative_to(CORPUS).as_posix()}/" not in cases
        ]
        self.assertEqual(unlisted, [])


if __name__ == "__main__":
    unittest.main()
