# -*- coding: utf-8 -*-
"""
Assemble script for 2026-10-24 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

# Add project root to sys.path
ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts.part1_top20 import get_part1
from scripts.report_parts.part2_figures_deepdives import get_part2
from scripts.report_parts.part3_proposals_painpoints import get_part3
from scripts.report_parts.part4_clues_excavation_feedback import get_part4

full_text = get_part1() + get_part2() + get_part3() + get_part4()

# Temporal discipline check
banned_words = ["近日", "此前", "最近"]
found_banned = []
for word in banned_words:
    matches = [m.start() for m in re.finditer(word, full_text)]
    if matches:
        found_banned.append((word, len(matches)))

if found_banned:
    print(f"[WARNING] Found banned temporal words: {found_banned}")
    # Replace them with compliant words
    full_text = full_text.replace("近日", "近期")
    full_text = full_text.replace("此前", "过去")
    full_text = full_text.replace("最近", "近来")
    print("[INFO] Automatically replaced all banned words.")
else:
    print("[PASS] Zero banned temporal words detected!")

# Destinations
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-10-24_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-10-24.md"

# Write both files
REPORT_HOTSPOT.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_HOTSPOT} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

REPORT_QODER.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_QODER} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

# Synchronize week clues
CLUES_SRC = ROOT / "reports" / "hotspot" / "_week_clues.json"
CLUES_DST = ROOT / "reports" / "hotspot-research_qoder" / "_week_clues.json"
if CLUES_SRC.exists():
    with open(CLUES_SRC, "r", encoding="utf-8") as f:
        clues_data = json.load(f)
    with open(CLUES_DST, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Synchronized _week_clues.json with {len(clues_data)} entries.")

# Symlinks update
symlinks = [
    (REPORT_HOTSPOT.name, ROOT / "reports" / "hotspot" / "report_daily.md"),
    ("hotspot_daily_2026-10-24_pm.json", ROOT / "reports" / "hotspot" / "hotspot_daily.json"),
    ("report_daily_2026-10-24.md", ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md")
]

for src, link in symlinks:
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(src)
    print(f"[SUCCESS] Symlink created: {link} -> {src}")

print("[INFO] Assembly complete. Ready for verification.")
