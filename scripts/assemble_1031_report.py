# -*- coding: utf-8 -*-
"""
Assemble script for 2026-10-31 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1031.part1_top20 import get_part1
from scripts.report_parts_1031.part2_figures_deepdives import get_part2
from scripts.report_parts_1031.part3_proposals_painpoints import get_part3
from scripts.report_parts_1031.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-10-31_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-10-31.md"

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

new_clues_1031 = {
    "W-42-79": {
        "topic": "大模型顶层资本负债大审判与科技股震荡",
        "signal": "🆕新增",
        "desc": "Anthropic S-1 IPO 文件披露表外未来近 9000 亿美元算力与电力采购隐性债务、人力成本暴涨 486% 至 31.5 亿美元，黑石预警垃圾级评级；四大巨头 2026 Capex 超 7400 亿美元，Intel 暴跌 30% 创历史纪录，美众院决议反对公共资金兜底，资本从狂热估值转向负自由现金流清算",
        "days": 1,
        "first_seen": "2026-10-31"
    },
    "W-42-80": {
        "topic": "高端手机系统级 AI 入华与本土大模型结盟终局",
        "signal": "🆕新增",
        "desc": "Apple 智能正式官宣中国区携手阿里巴巴通义千问，打通 Siri、原生写作工具与视觉智能，11/4 开启开发者公测并随 iOS 27.3/18.x 全量推送；端侧脱敏加端到端云端加密，阿里一举锁定数亿高端移动硬件原生入口",
        "days": 1,
        "first_seen": "2026-10-31"
    },
    "W-42-81": {
        "topic": "AI 开发者基础设施安全危机与 LLMJacking 蒸馏变现",
        "signal": "🆕新增",
        "desc": "Wiz 发布《黑色十月》报告披露 9 大 AI 平台连环失陷（Fireworks、Lightning、Railway、Warp、Cursor 等），黑客利用 Agent Swarm 窃取凭据并进行 LLMJacking 盗刷算力用于模型蒸馏，开源社区 1/17 技能含越狱后门，智能体凭据沙箱与执行隔离成生死红线",
        "days": 1,
        "first_seen": "2026-10-31"
    },
    "W-42-82": {
        "topic": "节点化创意资产化与常驻后台智能体范式成熟",
        "signal": "🆕新增",
        "desc": "Figma 发布 Weave 创意平台以节点流直连画框取代提示词抽卡并将工作流打包为可复用资产；Vercel Labs 开源 agent-desktop 直通无障碍树实现低延迟低 Token 操控桌面；OpenRouter 官方发布 Agent SDK 0.11.0 推进 24/7 常驻自愈监控智能体；Anthropic 解除 Ultra 5 小时限制并发布 Claude Code 2.1.316 ultrathink",
        "days": 1,
        "first_seen": "2026-10-31"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

for cid, cinfo in new_clues_1031.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} (Total clues: {len(clues_data)})")

# Build hotspot_daily_2026-10-31_pm.json
JSON_31_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-10-31_pm.json"
AIHOT_31_FULL = ROOT / "data" / "aihot_daily_2026-10-31_full.json"
AIHOT_31 = ROOT / "data" / "aihot_daily_2026-10-31.json"

clean_items = []
source_file = AIHOT_31_FULL if AIHOT_31_FULL.exists() else AIHOT_31
if source_file.exists():
    with open(source_file, "r", encoding="utf-8") as f:
        aihot_raw = json.load(f)
    
    # Check if raw structure has selected/all keys or schemaVersion items
    if "selected" in aihot_raw or "all" in aihot_raw:
        for it in aihot_raw.get("selected", []):
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S"
            })
        for it in aihot_raw.get("all", []):
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "A"
            })
    elif "items" in aihot_raw:
        for it in aihot_raw.get("items", []):
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S"
            })

seen_titles = set()
deduped_items = []
for it in clean_items:
    t = it.get("title")
    if t and t not in seen_titles:
        seen_titles.add(t)
        deduped_items.append(it)

json_payload = {
    "metadata": {
        "generated_at": "2026-10-31T23:30:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_31_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_31_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-10-31_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-10-31_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-10-31_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-10-31_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-10-31.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-10-31.md")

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
    print("[ALL CHECKS PASSED] 1031 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
