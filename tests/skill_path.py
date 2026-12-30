"""Put the installable skill package on sys.path so tests can import its scripts."""
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "deep-research-pro"
if str(SKILL) not in sys.path:
    sys.path.insert(0, str(SKILL))
