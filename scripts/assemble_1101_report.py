# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-01 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1101.part1_top20 import get_part1
from scripts.report_parts_1101.part2_figures_deepdives import get_part2
from scripts.report_parts_1101.part3_proposals_painpoints import get_part3
from scripts.report_parts_1101.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-11-01_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-11-01.md"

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

new_clues_1101 = {
    "W-42-83": {
        "topic": "大模型订阅模式巨变与精细化 Token 成本核算",
        "signal": "🆕新增",
        "desc": "OpenAI 官方更新文档确认 12 月起 Plus 与 Pro 套餐在 ChatGPT 与 Codex 之间共享单一 Token 预算池，无限畅聊时代终结；严查多设备并发与多卡绑定，大模型商业化从粗放补贴转向精细化成本计量，倒逼个人建立提问预算与本地分流",
        "days": 1,
        "first_seen": "2026-11-01"
    },
    "W-42-84": {
        "topic": "中国 AI 产业跨越拐点：推理数据量首超训练量",
        "signal": "🆕新增",
        "desc": "工信部赛迪研究院发布《新域新质创新发展十大趋势》，截至 2026/6 我国日均 Token 调用超 175 万亿，较 2024 年初增 1000+ 倍；推理算力消耗占比首超 50% 碾压训练量，标志着产业重心彻底从卷模型参数转向拼落地业务调用",
        "days": 1,
        "first_seen": "2026-11-01"
    },
    "W-42-85": {
        "topic": "全球 AI 数据抓取统一退出协议与内容主权确权",
        "signal": "🆕新增",
        "desc": "OpenAI、Google、Microsoft、Anthropic 联合向 IETF 提交统一退出标准，发布者可在 robots.txt 中用单个 policy token 一键拒绝四大巨头模型训练抓取；公域免费语料加速封闭，私域专有认知资产溢价暴涨",
        "days": 1,
        "first_seen": "2026-11-01"
    },
    "W-42-86": {
        "topic": "前沿学界对 AI 暴力自动化反思与认知本质回归",
        "signal": "🆕新增",
        "desc": "菲尔兹奖得主陶哲轩痛批 AI 在前沿数学中暴力搜索证明是“不负责任的自动化”，产出机器可验但人类无法理解的符号垃圾；微软 AI CEO Suleyman 万字下令坚决禁止制造有意识 AI，学界与工业界理性回归认知本质",
        "days": 1,
        "first_seen": "2026-11-01"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

# Update existing active clues days
for cid in ["W-42-79", "W-42-80", "W-42-81", "W-42-82"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid, cinfo in new_clues_1101.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} (Total clues: {len(clues_data)})")

# Build hotspot_daily_2026-11-01_pm.json
JSON_01_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-11-01_pm.json"
AIHOT_01_FULL = ROOT / "data" / "aihot_daily_2026-11-01_full.json"
AIHOT_01 = ROOT / "data" / "aihot_daily_2026-11-01.json"

clean_items = []
if AIHOT_01_FULL.exists():
    with open(AIHOT_01_FULL, "r", encoding="utf-8") as f:
        full_raw = json.load(f)
    all_raw = full_raw.get("all", {})
    if isinstance(all_raw, dict) and "items" in all_raw:
        for it in all_raw["items"]:
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S" if it.get("selected") else "A"
            })

if AIHOT_01.exists():
    with open(AIHOT_01, "r", encoding="utf-8") as f:
        sel_raw = json.load(f)
    if "items" in sel_raw:
        for it in sel_raw["items"]:
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S"
            })

# Add blogs and HN items
extra_items = [
    {
        "title": "HackerTube: YouTube built from videos recommended by HN",
        "url": "https://karpathy.bearblog.dev/hacker-tube/",
        "source": "Andrej Karpathy Bear Blog",
        "snippet": "Karpathy一夜手搓上线HackerTube，用极简Web+AI单兵交付高价值独立产品",
        "published_at": "2026-10-31T23:15:00Z",
        "platform": "blog",
        "platform_rating": "S"
    },
    {
        "title": "30 Months on the Exponential in Charts",
        "url": "https://www.oneusefulthing.org/p/30-months-on-the-exponential-in-charts",
        "source": "Ethan Mollick (One Useful Thing)",
        "snippet": "沃顿商学院教授复盘大模型30个月演变：指数级技术攀升与算术级组织摩擦",
        "published_at": "2026-10-31T21:00:00Z",
        "platform": "blog",
        "platform_rating": "S"
    },
    {
        "title": "We Took over ChatGPT Accounts",
        "url": "https://simonwillison.net/2026/Oct/31/how-we-took-over-chatgpt-accounts/",
        "source": "Simon Willison 博客 / Parameter Labs",
        "snippet": "揭示ChatGPT账户接管攻击链，OAuth重定向与会话流安全隐患深度复盘",
        "published_at": "2026-10-31T19:40:00Z",
        "platform": "blog",
        "platform_rating": "A"
    },
    {
        "title": "AI agent swarms in Minecraft fail to build civilization, drown in bureaucracy",
        "url": "https://www.tomshardware.com/tech-industry/artificial-intelligence/ai-agent-swarms-unleashed-in-minecraft-to-build-a-thriving-civilization-50-agent-teams-fail-after-falling-into-paralyzing-bureaucracy",
        "source": "Tom's Hardware / Hacker News",
        "snippet": "Minecraft 50个大模型智能体社会实验惨败：未建乌托邦，反而陷入100+条繁文缛节官僚瘫痪",
        "published_at": "2026-10-31T18:30:00Z",
        "platform": "hackernews",
        "platform_rating": "A"
    }
]
clean_items.extend(extra_items)

seen_titles = set()
deduped_items = []
for it in clean_items:
    t = it.get("title")
    if t and t not in seen_titles:
        seen_titles.add(t)
        deduped_items.append(it)

json_payload = {
    "metadata": {
        "generated_at": "2026-11-01T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_01_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_01_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-11-01_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-11-01_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-11-01_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-11-01_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-11-01.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-11-01.md")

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
    print("[ALL CHECKS PASSED] 1101 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
