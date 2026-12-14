"""Check README.md for the mistakes GitHub won't warn about.

GitHub hides every GIF until its script swaps in a player, and it skips any link that holds more than one
element, so a GIF sharing a link with another image never shows. Also checks that every local image exists.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def problems(text):
    found = []
    for link in re.findall(r"<a\b[^>]*>(.*?)</a>", text, flags=re.S):
        images = re.findall(r"<img\b", link)
        if len(images) > 1:
            found.append(f"one link holds {len(images)} images; give each image its own <a>: {link.strip()[:80]}")
    for src in re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', text) + re.findall(r'srcset="([^"]+)"', text):
        if not src.startswith(("http://", "https://")) and not (ROOT / src).exists():
            found.append(f"missing image: {src}")
    return found


if __name__ == "__main__":
    issues = problems((ROOT / "README.md").read_text(encoding="utf-8"))
    for issue in issues:
        print("README.md:", issue)
    sys.exit(1 if issues else 0)
