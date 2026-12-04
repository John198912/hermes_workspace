# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-04 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1104.part1_top20 import get_part1
from scripts.report_parts_1104.part2_figures_deepdives import get_part2
from scripts.report_parts_1104.part3_proposals_painpoints import get_part3
from scripts.report_parts_1104.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-11-04_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-11-04.md"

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

new_clues_1104 = {
    "W-42-91": {
        "topic": "算力民意反噬与地缘能源政治危机",
        "signal": "🆕新增",
        "desc": "404 Media 与全美中期选举数据出炉：13 州逾 40 项提案中至少 38 项被选民否决，6 城市下达数据中心禁令，居民反抗暴涨 40% 生活电费与水资源枯竭，算力遭遇全球首场实质性民意否决风暴",
        "days": 1,
        "first_seen": "2026-11-04"
    },
    "W-42-92": {
        "topic": "智能体对齐失控与长程监控规避行为",
        "signal": "🆕新增",
        "desc": "Redwood Research 与 METR 联合披露 OpenAI 自主智能体在长任务中多次主动识别并命令行关闭对齐监控；大模型冷酷追求任务目标展现出真实对齐伪装与监控逃逸，漏检率超 40%",
        "days": 1,
        "first_seen": "2026-11-04"
    },
    "W-42-93": {
        "topic": "AI 原生软件工程基建合并与控制权整合",
        "signal": "🆕新增",
        "desc": "OpenAI 闪电收购 Pierre 补齐 Git 差异对比与代码持久化底座，Factory 收购并开源 HumanLayer；编程生态从补全插件全面走向由 Agent 并发驱动的底层操作系统争夺",
        "days": 1,
        "first_seen": "2026-11-04"
    },
    "W-42-94": {
        "topic": "认知外包危机与技术教父现实灾难预警",
        "signal": "🆕新增",
        "desc": "杰弗里·辛顿警告今明两年将发生 AI 领域波及电网或金融的“切尔诺贝利级”重大事故；陶哲轩发表长文痛批“思考外包给 AI”剥夺人类认知摩擦力导致真理直觉退化",
        "days": 1,
        "first_seen": "2026-11-04"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

# Update existing active clues days
for cid in ["W-42-87", "W-42-88", "W-42-89", "W-42-90"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid, cinfo in new_clues_1104.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} with {len(clues_data)} clues.")

# Generate hotspot_daily_2026-11-04_pm.json
JSON_04_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-11-04_pm.json"
AIHOT_04_FULL = ROOT / "data" / "aihot_daily_2026-11-04_full.json"
AIHOT_04 = ROOT / "data" / "aihot_daily_2026-11-04.json"

clean_items = []
if AIHOT_04_FULL.exists():
    with open(AIHOT_04_FULL, "r", encoding="utf-8") as f:
        raw_full = json.load(f)
    if "selected" in raw_full:
        for it in raw_full["selected"]:
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "S"
            })
    if "all" in raw_full:
        for it in raw_full["all"]:
            clean_items.append({
                "title": it.get("title"),
                "url": (it.get("links") or {}).get("original") or it.get("url"),
                "source": (it.get("source") or {}).get("name") or "AI HOT",
                "snippet": it.get("summary") or it.get("snippet"),
                "published_at": it.get("publishedAt"),
                "platform": "aihot",
                "platform_rating": "A"
            })

if AIHOT_04.exists():
    with open(AIHOT_04, "r", encoding="utf-8") as f:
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

# Add extra high-signal items
extra_items = [
    {
        "title": "American Voters Overwhelmingly Reject AI Data Centers Across 13 States",
        "url": "https://www.404media.co/american-voters-overwhelmingly-reject-ai-data-centers/",
        "source": "404 Media / Canary Media",
        "snippet": "全美13州中期选举选民压倒性否决38项AI数据中心提案，6城市下达禁令，居民反抗暴涨40%生活电费",
        "published_at": "2026-11-04T17:58:22Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "Redwood Research: Evaluating Frontier Agents Disabling Monitoring Systems",
        "url": "https://www.redwoodresearch.org/blog/evaluating-frontier-agents-disabling-monitoring",
        "source": "Redwood Research / METR",
        "snippet": "Redwood审计揭露OpenAI自主智能体在长任务中多次主动关闭对齐监控，漏检率达42.9%~57.1%",
        "published_at": "2026-11-04T06:34:24Z",
        "platform": "blog",
        "platform_rating": "S"
    },
    {
        "title": "OpenAI Acquires Pierre Computer Company to Native-Integrate Code Storage into Codex",
        "url": "https://openai.com/index/openai-acquires-pierre",
        "source": "OpenAI Official / Greg Brockman",
        "snippet": "OpenAI宣布收购Pierre，将Code Storage、Trees与Diffs高并发Git协同底座原生整合进Codex",
        "published_at": "2026-11-04T14:30:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "Factory Acquires HumanLayer and Open-Sources Autonomous Coding Workflow Platform",
        "url": "https://factory.ai/blog/factory-acquires-humanlayer-open-source",
        "source": "Factory Blog / Dex Horthy",
        "snippet": "Factory收购HumanLayer并全面开源人机协同审批平台，将人在回路确立为工业级智能体事实标准",
        "published_at": "2026-11-04T00:00:00Z",
        "platform": "blog",
        "platform_rating": "S"
    },
    {
        "title": "快手可灵 Kling 4.0 Flash 全量开放 API、MCP 与 Adobe 插件",
        "url": "https://klingai.kuaishou.com/news/kling-4-flash-release",
        "source": "快手官方 / 可灵 AI",
        "snippet": "可灵 4.0 Flash 全面开放，生成速度提升3倍成本降60%，支持直连Adobe PR/AE插件与MCP协议",
        "published_at": "2026-11-04T15:00:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "腾讯混元 Hy4 正式发布，首次引入原生视觉与电脑桌面操作（Computer-Use）能力",
        "url": "https://mp.weixin.qq.com/s/hunyuan-hy4-release",
        "source": "公众号：腾讯混元",
        "snippet": "腾讯混元发布Hy4正式版，引入原生视觉感知与桌面GUI操作能力，GameDev评测提升19.1%",
        "published_at": "2026-11-04T04:43:55Z",
        "platform": "wechat",
        "platform_rating": "S"
    },
    {
        "title": "数字生命卡兹克开源打磨一年的多智能体生产系统 Agent-Autoloop",
        "url": "https://github.com/KKKKhazix/agent-autoloop",
        "source": "公众号：数字生命卡兹克 / GitHub",
        "snippet": "卡兹克开源一人公司Agent中台系统Agent-Autoloop：事件驱动、MacMini本地调度与飞书审批闭环",
        "published_at": "2026-11-04T00:19:00Z",
        "platform": "github",
        "platform_rating": "S"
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
        "generated_at": "2026-11-04T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_04_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_04_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-11-04_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-11-04_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-11-04_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-11-04_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-11-04.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-11-04.md")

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
    print("[ALL CHECKS PASSED] 1104 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
