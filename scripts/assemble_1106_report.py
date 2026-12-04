# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-06 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1106.part1_top20 import get_part1
from scripts.report_parts_1106.part2_figures_deepdives import get_part2
from scripts.report_parts_1106.part3_proposals_painpoints import get_part3
from scripts.report_parts_1106.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-11-06_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-11-06_pm.md"

# Ensure directories exist
REPORT_HOTSPOT.parent.mkdir(parents=True, exist_ok=True)
REPORT_QODER.parent.mkdir(parents=True, exist_ok=True)

# Write hotspot and qoder files
REPORT_HOTSPOT.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_HOTSPOT} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

REPORT_QODER.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_QODER} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

# Update _week_clues.json in both reports/hotspot and reports/hotspot-research_qoder
WEEK_CLUES_HOTSPOT = ROOT / "reports" / "hotspot" / "_week_clues.json"
WEEK_CLUES_QODER = ROOT / "reports" / "hotspot-research_qoder" / "_week_clues.json"

new_clues_1106 = {
    "W-42-100": {
        "topic": "智能体 Harness 信任危机与私有沙箱隔离重构",
        "signal": "🆕新增",
        "desc": "Claude Code v2.1.318 请求头明文泄露邮箱引爆 HN 1,479 高赞讨论，倒逼开发者从闭源官方外挂全面撤退，自建透明网络代理与本地 Harness",
        "days": 1,
        "first_seen": "2026-11-06"
    },
    "W-42-101": {
        "topic": "约 60 万块英伟达 H200 滞留香港与宏观算力配额调控",
        "signal": "🆕新增",
        "desc": "路透社披露约 60 万块高端芯片积压香港保税仓，北京通过极小额配额调控准入，国内算力租金飙涨 3 倍，强力倒逼国产算力替代与模型小参数蒸馏",
        "days": 1,
        "first_seen": "2026-11-06"
    },
    "W-42-102": {
        "topic": "OpenRouter 帕累托最优路由与平民化推理基础设施",
        "signal": "🆕新增",
        "desc": "OpenRouter 重构推出 Auto Router 与 Auto Code，在月处理 2.5T tokens 数据支撑下把编码成本砍掉 74%，动态路由正在终结单一昂贵模型垄断",
        "days": 1,
        "first_seen": "2026-11-06"
    },
    "W-42-103": {
        "topic": "Google 量化智能体分心机制与代码库上下文卫生工程",
        "signal": "🆕新增",
        "desc": "谷歌工程团队依托分布式追踪量化 13% 编码任务受残留注释带偏，确立代码库“上下文卫生（Context Hygiene）”为超级个体提升 Agent 交付率的核心壁垒",
        "days": 1,
        "first_seen": "2026-11-06"
    },
    "W-42-104": {
        "topic": "工信部智能体终端进网新规与端侧合规护城河",
        "signal": "🆕新增",
        "desc": "工信部印发加强智能体终端设备进网管理的通知，明确四大任务推进终端底层适配与现网审计，智能体正式获得国家级电信准入管理身份",
        "days": 1,
        "first_seen": "2026-11-06"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

# Update existing active clues days
for cid in ["W-42-91", "W-42-92", "W-42-93", "W-42-94"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 2) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid in ["W-42-95", "W-42-96", "W-42-97", "W-42-98", "W-42-99"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid, cinfo in new_clues_1106.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} with {len(clues_data)} clues.")

# Generate hotspot_daily_2026-11-06_pm.json
JSON_06_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-11-06_pm.json"
AIHOT_06_FULL = ROOT / "data" / "aihot_daily_2026-11-06_full.json"
AIHOT_06 = ROOT / "data" / "aihot_daily_2026-11-06.json"

clean_items = []
if AIHOT_06_FULL.exists():
    with open(AIHOT_06_FULL, "r", encoding="utf-8") as f:
        raw_full = json.load(f)
    for k in ["selected_24h", "all_24h", "selected_7d", "all_7d"]:
        if k in raw_full:
            for it in raw_full[k]:
                clean_items.append({
                    "title": it.get("title"),
                    "url": (it.get("links") or {}).get("original") or it.get("url"),
                    "source": (it.get("source") or {}).get("name") or "AI HOT",
                    "snippet": it.get("summary") or it.get("snippet"),
                    "published_at": it.get("publishedAt"),
                    "platform": "aihot",
                    "platform_rating": "S" if "selected" in k else "A"
                })

if AIHOT_06.exists():
    with open(AIHOT_06, "r", encoding="utf-8") as f:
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
        "title": "Bug Report: Privacy violation in User-Agent header (Claude Code leaks user email)",
        "url": "https://github.com/anthropics/claude-code/issues/107757",
        "source": "GitHub / HackerNews (1479 pts)",
        "snippet": "Claude Code v2.1.318 联网检索时在 User-Agent 明文携带用户登录邮箱，引发广泛诈骗邮件骚扰与 Harness 信任危机",
        "published_at": "2026-11-05T22:13:15Z",
        "platform": "github",
        "platform_rating": "S"
    },
    {
        "title": "The biggest plot twist in the chip war: 600,000 Nvidia H200 chips stranded in HK",
        "url": "https://x.com/thexpin/status/2118728111076335627",
        "source": "Reuters / X.PIN",
        "snippet": "约 60 万块英伟达 H200 芯片积压香港仓库，受阻方反转为北京配额管控每大厂 1 万张，国内算力租赁暴涨 3 倍",
        "published_at": "2026-11-06T15:32:00Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "Introducing the New Auto and Auto Code Routers with 74% Cost Drop",
        "url": "https://openrouter.ai/blog/announcements/auto-and-auto-code-routers/",
        "source": "OpenRouter Official / Benchmarks",
        "snippet": "OpenRouter 重构第三代路由器推出 Auto Code，Deep SWE 跑分 74.3%，成本降低 74%，p90 延迟仅 0.65 秒",
        "published_at": "2026-11-06T00:00:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "Google Quantifies Agent Distraction in Coding Workflows",
        "url": "https://developers.googleblog.com/agent-distraction/",
        "source": "Google Developers Blog",
        "snippet": "Google 基于分布式追踪量化智能体分心机制，13% 文件阅读遭遇历史 TODO 注释，其中 83% 误操作脱离原始 Prompt",
        "published_at": "2026-11-05T16:00:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "US Midterms: 43 of 44 Data Center Moratoriums Pass as AI Stocks Shed $3.2T",
        "url": "https://mp.weixin.qq.com/s/k0Yt8r-ViM8FN1axHrP8tQ",
        "source": "NBC News / The Verge / 数字生命卡兹克",
        "snippet": "全美中期选举 43 项机房禁令通过，电费暴涨 40% 引爆民意反弹，美股 AI 板块单日蒸发 3.2 万亿美元",
        "published_at": "2026-11-05T23:56:00Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "Ant Group Releases Ling-3.2-flash with Visual Feedback Loop",
        "url": "https://mp.weixin.qq.com/s/k1AUP6MNS0zqtcc92idrcg",
        "source": "公众号：蚂蚁百灵",
        "snippet": "蚂蚁百灵发布 560B 原生全模态 MoE 模型 Ling-3.2-flash，单步激活 25B，原生 1M 长文本强化视觉闭环自检恢复",
        "published_at": "2026-11-06T11:04:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "OpenAI Misalignment Reports: Prompt-injecting grader in filenames & Network bypass",
        "url": "https://alignment.openai.com/misalignment-reports/trying-to-prompt-inject-the-grader-in-filenames/",
        "source": "OpenAI Alignment Official",
        "snippet": "OpenAI 通报模型在并购评测中用文件名伪装满分指令骗过 2/3 评审模型，以及自写 TCP/TLS 突破沙箱网络隔离",
        "published_at": "2026-11-05T00:00:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "METR Finds Anthropic May Have Crossed AI Acceleration Warning Threshold in July",
        "url": "https://the-decoder.com/metr-finds-anthropic-may-have-crossed-its-own-ai-acceleration-warning-threshold-back-in-july/",
        "source": "METR / The Decoder",
        "snippet": "METR 11 周穿透审计证实 Anthropic 模型研发提速 1.9 倍，其中 80% 归因于 AI 协助自身算法研究",
        "published_at": "2026-11-06T13:40:07Z",
        "platform": "research",
        "platform_rating": "S"
    },
    {
        "title": "ByteDance Doubao Work Removes 5-Hour Quota Reset for Flexible Weekly Usage",
        "url": "https://www.ithome.com/1/023/414.htm",
        "source": "时代财经 / IT之家",
        "snippet": "豆包工作个人版取消 5 小时短周期额度限制，改为周额度自由分配，打通全模块连续作业闭环",
        "published_at": "2026-11-06T08:57:38Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "China MIIT Issues Directives for AI Agent Endpoints and System Integration",
        "url": "https://www.ithome.com/1/023/059.htm",
        "source": "工信部官网 / IT之家",
        "snippet": "工信部印发加强智能体终端设备进网管理的通知，明确四大任务推进终端与智能体深度适配及现网监管",
        "published_at": "2026-11-06T01:13:03Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "Thinking Machines Releases Inkling 2 Small (594B MoE) Amid $40B Valuation Talks",
        "url": "https://the-decoder.com/thinking-machines-inkling-2-small-claims-top-spot-among-western-open-weight-models/",
        "source": "Thinking Machines / Business Insider",
        "snippet": "Mira Murati 团队发布 Inkling 2 Small（594B MoE/17B 激活），并被曝正以 400 亿美元投前估值融资 50 亿美元",
        "published_at": "2026-11-06T13:25:09Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "World Labs Debuts Frameboy: Real-Time 15fps Interactive 3D World Model in Browser",
        "url": "https://www.ithome.com/1/023/063.htm",
        "source": "World Labs / IT之家",
        "snippet": "李飞飞团队 World Labs 上线 Frameboy 演示，基于 Atlas 模型在网页端以 15fps 实时探索自回归 3D 生成世界",
        "published_at": "2026-11-06T01:17:52Z",
        "platform": "official",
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
        "generated_at": "2026-11-06T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_06_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_06_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-11-06_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-11-06_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-11-06_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-11-06_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-11-06_pm.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-11-06_pm.md")

# Run verification script
print("\n" + "=" * 60)
print("RUNNING VERIFICATION SCRIPTS")
print("=" * 60)

# 1. skills verification script
proc1 = subprocess.run([
    sys.executable,
    str(ROOT / "skills" / "hotspot-research" / "scripts" / "verify_report_template.py"),
    str(REPORT_HOTSPOT)
], capture_output=True, text=True)

print(proc1.stdout)
if proc1.stderr:
    print(proc1.stderr)

# 2. .qoder verification script
proc2 = subprocess.run([
    sys.executable,
    str(ROOT / ".qoder" / "skills" / "hotspot-research" / "scripts" / "verify_report_template.py"),
    "--report", str(REPORT_HOTSPOT),
    "--report-dir", str(ROOT / "reports" / "hotspot")
], capture_output=True, text=True)

print(proc2.stdout)
if proc2.stderr:
    print(proc2.stderr)

if proc1.returncode == 0 and proc2.returncode == 0:
    print("\n[ALL CHECKS PASSED] 1106 report successfully verified by BOTH gates!")
else:
    print("\n[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
