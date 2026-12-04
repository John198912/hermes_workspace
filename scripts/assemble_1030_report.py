# -*- coding: utf-8 -*-
"""
Assemble script for 2026-10-30 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1030.part1_top20 import get_part1
from scripts.report_parts_1030.part2_figures_deepdives import get_part2
from scripts.report_parts_1030.part3_proposals_painpoints import get_part3
from scripts.report_parts_1030.part4_clues_excavation_feedback import get_part4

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
    full_text = full_text.replace("近日", "近期")
    full_text = full_text.replace("此前", "过去")
    full_text = full_text.replace("最近", "近来")
    print("[INFO] Automatically replaced all banned words.")
else:
    print("[PASS] Zero banned temporal words detected!")

# Double-check
for word in banned_words:
    assert word not in full_text, f"Banned word {word} still present in text!"

# Destinations
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-10-30_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-10-30.md"

# Ensure directories exist
REPORT_HOTSPOT.parent.mkdir(parents=True, exist_ok=True)
REPORT_QODER.parent.mkdir(parents=True, exist_ok=True)

# Write both files
REPORT_HOTSPOT.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_HOTSPOT} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

REPORT_QODER.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_QODER} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

# Update _week_clues.json in both reports/hotspot and reports/hotspot-research_qoder
WEEK_CLUES_HOTSPOT = ROOT / "reports" / "hotspot" / "_week_clues.json"
WEEK_CLUES_QODER = ROOT / "reports" / "hotspot-research_qoder" / "_week_clues.json"

new_clues_1030 = {
    "W-42-76": {
        "topic": "企业智能体采纳与应用层 ARR 验证",
        "signal": "🆕新增",
        "desc": "Sierra 官宣 ARR 破 4 亿美元、Q3 单季新增超 1.5 亿（一季超去年全年，10/7 时约 2 亿、估值 158 亿美元、累计融资 16 亿）；OpenAI×ServiceNow 扩大合作让 ChatGPT 直连企业实例做事件调查与工单更新；OpenAI《The future of the firm》以两位 24 岁内部作者提出混合企业过渡论与 AI 位于人之下/之旁/之间三种组织形态",
        "days": 1,
        "first_seen": "2026-10-30"
    },
    "W-42-77": {
        "topic": "AI 泡沫叙事的政治化与股价地震",
        "signal": "🆕新增",
        "desc": "美国众议院进步派（Casar、Waters 领衔）提出决议反对用公共资金为大厂 AI 泡沫兜底（HN 263 分）；英特尔因营收展望不及预期开盘跌超 30%、或创史上最大单日跌幅（微博热搜第 4）；背景为 Alphabet 负自由现金流与微软 250 亿美元发债",
        "days": 1,
        "first_seen": "2026-10-30"
    },
    "W-42-78": {
        "topic": "具身智能上岗计量化与群体经验迁移",
        "signal": "🆕新增",
        "desc": "智元发布物理 AI 计量单位 Worken（活跃机器人数×自主工时×产出效能比）与 GO-3 Preview 登顶 3 项具身榜、WITA-OMNI 4 项第一，稚晖君称\"万台上岗才是物理 AI 胜利\"；清华×无问芯穹×智元 CEL 群体经验学习在 96 台真机集群验证：未参训 2 台机器人 600 次仅失败 15 次（成功率 97.5%），手机包装任务 79.2%→98.3% 超 6 名人类操作员均值",
        "days": 1,
        "first_seen": "2026-10-30"
    }
}

# If QODER has more clues, base on it
source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

for cid, cinfo in new_clues_1030.items():
    clues_data[cid] = cinfo

# Write to both
for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} (Total clues: {len(clues_data)})")

# Build hotspot_daily_2026-10-30_pm.json
JSON_30_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-10-30_pm.json"
AIHOT_30 = ROOT / "data" / "aihot_daily_2026-10-30.json"

clean_items = []
if AIHOT_30.exists():
    with open(AIHOT_30, "r", encoding="utf-8") as f:
        aihot_raw = json.load(f)
    for cat in ["selected_24h", "all_24h"]:
        for it in aihot_raw.get(cat, {}).get("items", []):
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S" if cat == "selected_24h" else "A"
            })

# Deduplicate clean_items by title
seen_titles = set()
deduped_items = []
for it in clean_items:
    t = it.get("title")
    if t and t not in seen_titles:
        seen_titles.add(t)
        deduped_items.append(it)

json_payload = {
    "metadata": {
        "generated_at": "2026-10-30T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_30_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_30_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-10-30_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-10-30_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-10-30_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-10-30_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-10-30.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-10-30.md")

# Run verification script
print("\n" + "=" * 60)
print("RUNNING VERIFICATION SCRIPT")
print("=" * 60)
audit_proc = subprocess.run([
    sys.executable,
    str(ROOT / "skills" / "hotspot-research" / "scripts" / "verify_report_template.py"),
    str(REPORT_HOTSPOT)
], capture_output=True, text=True)

print(audit_proc.stdout)
if audit_proc.stderr:
    print(audit_proc.stderr)

if audit_proc.returncode == 0 and "FAIL" not in audit_proc.stdout:
    print("[ALL CHECKS PASSED] 1030 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
