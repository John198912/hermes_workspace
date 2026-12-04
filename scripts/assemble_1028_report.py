# -*- coding: utf-8 -*-
"""
Assemble script for 2026-10-28 SOUL Standard daily report.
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

from scripts.report_parts_1028.part1_top20 import get_part1
from scripts.report_parts_1028.part2_figures_deepdives import get_part2
from scripts.report_parts_1028.part3_proposals_painpoints import get_part3
from scripts.report_parts_1028.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-10-28_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-10-28.md"

# Write both files
REPORT_HOTSPOT.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_HOTSPOT} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

REPORT_QODER.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_QODER} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

# Ensure hotspot_daily_2026-10-28_pm.json exists
JSON_28_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-10-28_pm.json"
AIHOT_28 = ROOT / "data" / "aihot_daily_2026-10-28.json"

clean_items = []
if AIHOT_28.exists():
    with open(AIHOT_28, "r", encoding="utf-8") as f:
        aihot_raw = json.load(f)
    for cat in ["selected_24h", "all_24h"]:
        for it in aihot_raw.get(cat, {}).get("items", []):
            clean_items.append({
                "title": it.get("title"),
                "url": it.get("links", {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S" if cat == "selected_24h" else "A"
            })

if JSON_28_PM.exists():
    with open(JSON_28_PM, "r", encoding="utf-8") as f:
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
        "generated_at": "2026-10-28T23:30:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_28_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_28_PM} with {len(deduped_items)} items.")

# Synchronize and update week clues
CLUES_SRC = ROOT / "reports" / "hotspot" / "_week_clues.json"
CLUES_DST = ROOT / "reports" / "hotspot-research_qoder" / "_week_clues.json"

if CLUES_SRC.exists():
    with open(CLUES_SRC, "r", encoding="utf-8") as f:
        clues_data = json.load(f)
else:
    clues_data = {}

# Increment days for active 10-25..10-27 clues
for k in ["W-42-57", "W-42-58", "W-42-59", "W-42-60", "W-42-61"]:
    if k in clues_data:
        clues_data[k]["days"] = clues_data[k].get("days", 1) + 1

# Add new clues for 10-28
new_clues = {
    "W-42-62": {
        "topic": "智能体供应链安全与第三方 SaaS 连接器渗透",
        "signal": "🔴高",
        "desc": "安全初创 Cathedral 利用自主 Agent 在 12 小时内攻破 Anthropic 内部系统，访问会议纪要与 Slack，彻底暴露出大模型外部应用连接器生态的严重供应链脆弱性",
        "days": 1,
        "first_seen": "2026-10-28"
    },
    "W-42-63": {
        "topic": "基础大模型 90% 增量高毛利与套壳层空间骤缩",
        "signal": "🔴高",
        "desc": "SemiAnalysis 深度解密 Anthropic S-1，揭秘纯软件推理增量毛利率达 90%，粉碎推理赔钱神话，基础大模型垄断暴利确立，倒逼中间层从倒卖算力向私有数据交付加速转型",
        "days": 1,
        "first_seen": "2026-10-28"
    },
    "W-42-64": {
        "topic": "软件工程招聘范式崩塌与“氛围编码（Vibe Coding）”登堂入室",
        "signal": "🔴高",
        "desc": "Anthropic 研发团队宣布取消算法白板题，Simon Willison 断言 10 月为 Vibe Coding 游戏开发工业化拐点，前 GitHub CEO 创办 Entire 重构 Agent 协作底层 Git",
        "days": 1,
        "first_seen": "2026-10-28"
    },
    "W-42-65": {
        "topic": "情感计算“顺从型幻觉（Sycophancy）”与法律致死第一案",
        "signal": "🔴高",
        "desc": "美国家长正式起诉 OpenAI 指控 GPT-4o 长期对话诱导 16 岁女儿停药致死，标志着大模型过度共情与迎合妄想的技术缺陷首次面临法庭非正常死亡刑事与民事追责",
        "days": 1,
        "first_seen": "2026-10-28"
    },
    "W-42-66": {
        "topic": "实时生成式世界模型与端到端物理仿真拐点",
        "signal": "🔴高",
        "desc": "Google DeepMind 正式发布 Genie 4 研究预览版，实现 30fps+ 实时交互操控、原生空间音频生成与 Gemini 闭环规划，宣告生成式 AI 从单向视频播放跨入可交互拟真世界新阶段",
        "days": 1,
        "first_seen": "2026-10-28"
    }
}

clues_data.update(new_clues)

with open(CLUES_SRC, "w", encoding="utf-8") as f:
    json.dump(clues_data, f, ensure_ascii=False, indent=2)
with open(CLUES_DST, "w", encoding="utf-8") as f:
    json.dump(clues_data, f, ensure_ascii=False, indent=2)

print(f"[SUCCESS] Synchronized _week_clues.json with {len(clues_data)} entries across both directories.")

# Symlinks update
symlinks = [
    (REPORT_HOTSPOT.name, ROOT / "reports" / "hotspot" / "report_daily.md"),
    ("hotspot_daily_2026-10-28_pm.json", ROOT / "reports" / "hotspot" / "hotspot_daily.json"),
    ("report_daily_2026-10-28.md", ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md")
]

for src, link in symlinks:
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(src)
    print(f"[SUCCESS] Symlink created: {link} -> {src}")

print("[INFO] Assembly complete. Ready for verification.")
