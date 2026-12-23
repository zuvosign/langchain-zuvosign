"""The listing text keeps LangChain's written limit (a short description of at most 160 characters)."""

from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_description_fits_and_has_no_dash() -> None:
    with open(os.path.join(ROOT, "docs", "listing-issue.md"), encoding="utf-8") as f:
        text = f.read()
    desc = re.search(r"\| Short provider description \(at most 160 characters\) \| `([^`]+)` \|", text)
    assert desc
    assert len(desc.group(1)) <= 160
    assert f"has {len(desc.group(1))} characters" in text
    assert "\u2014" not in desc.group(1) and "\u2013" not in desc.group(1)
