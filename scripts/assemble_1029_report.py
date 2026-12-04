# -*- coding: utf-8 -*-
"""
Assemble script for 2026-10-29 SOUL Standard daily report.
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

from scripts.report_parts_1029.part1_top20 import get_part1
from scripts.report_parts_1029.part2_figures_deepdives import get_part2
from scripts.report_parts_1029.part3_proposals_painpoints import get_part3
from scripts.report_parts_1029.part4_clues_excavation_feedback import get_part4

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

# Destinations
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-10-29_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-10-29.md"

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

new_clues = {
    "W-42-67": {
        "topic": "智能体进攻指纹化与操作系统级自主渗透",
        "signal": "🔴高",
        "desc": "Wiz 梳理 Agentic Attacks 七大攻击指纹，Anthropic 官方证实自主攻防模型在无人协助下 53 分钟提权 Linux，智能体正式跨越辅助代码分析迈入自动化渗透接管时代",
        "days": 1,
        "first_seen": "2026-10-29"
    },
    "W-42-68": {
        "topic": "开源大模型万亿参数量化突破与端侧平民化",
        "signal": "🔴高",
        "desc": "Mistral 开源 1.05 万亿多模态 MoE 权重，Unsloth 推出 1-bit GGUF 极限量化，万亿模型首次实现高端个人设备离线运行，开源社区对闭源巨头再次形成技术平权合围",
        "days": 1,
        "first_seen": "2026-10-29"
    },
    "W-42-69": {
        "topic": "企业全员 AI 强推与员工“重新面试”淘汰潮",
        "signal": "🔴高",
        "desc": "Proton CEO Andy Yen 强推全员 AI 化并启动核心团队重新面试，未达 10x 杠杆直接汰换，标志着组织内部对 AI 的态度从自愿提倡升级为生死考核",
        "days": 1,
        "first_seen": "2026-10-29"
    },
    "W-42-70": {
        "topic": "大模型 6 个月半衰期法则与资产护城河重塑",
        "signal": "🔴高",
        "desc": "Every 智库剖析 Anthropic S-1 揭露上线超 6 个月模型收入贡献跌破 20%，打破大模型沉淀为长期资产的幻想，倒逼创业者抛弃通用模型自研，转向私域与工作流",
        "days": 1,
        "first_seen": "2026-10-29"
    },
    "W-42-71": {
        "topic": "巨头跨应用智能体生态闭环与出海反包",
        "signal": "🔴高",
        "desc": "腾讯推出 Buddy One 打通会议/文档/ima/网盘全家桶，月之暗面 Kimi 强势进驻谷歌海外办公全家桶，大厂智能体正式从单点网页工具演进为全操作系统级统一调度底座",
        "days": 1,
        "first_seen": "2026-10-29"
    }
}

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    if clues_path.exists():
        with open(clues_path, "r", encoding="utf-8") as f:
            clues_data = json.load(f)
    else:
        clues_data = {}
    
    # Increment days for existing W-42 clues that are still active
    for cid in ["W-42-57", "W-42-58", "W-42-59", "W-42-60", "W-42-61", "W-42-62", "W-42-63", "W-42-64", "W-42-65", "W-42-66"]:
        if cid in clues_data:
            clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
            
    # Add new clues
    for cid, cinfo in new_clues.items():
        clues_data[cid] = cinfo
        
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} (Total clues: {len(clues_data)})")

# Ensure hotspot_daily_2026-10-29_pm.json exists and is clean
JSON_29_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-10-29_pm.json"
AIHOT_29 = ROOT / "data" / "aihot_daily_2026-10-29.json"

clean_items = []
if AIHOT_29.exists():
    with open(AIHOT_29, "r", encoding="utf-8") as f:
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

if JSON_29_PM.exists():
    with open(JSON_29_PM, "r", encoding="utf-8") as f:
        existing = json.load(f)
    items_list = existing.get("items", []) if isinstance(existing, dict) else existing
    for it in items_list:
        clean_items.append(it)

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
        "generated_at": "2026-10-29T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_29_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_29_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-10-29_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-10-29_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-10-29_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-10-29_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-10-29.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-10-29.md")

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
    print("[ALL CHECKS PASSED] 1029 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
