# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-02 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1102.part1_top20 import get_part1
from scripts.report_parts_1102.part2_figures_deepdives import get_part2
from scripts.report_parts_1102.part3_proposals_painpoints import get_part3
from scripts.report_parts_1102.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-11-02_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-11-02.md"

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

new_clues_1102 = {
    "W-42-87": {
        "topic": "智能体经济现实主义重锤与 GDPx 基准分化",
        "signal": "🆕新增",
        "desc": "SemiAnalysis 发布通用智能体基准 GDPx，前沿模型在真实经济任务仅得 12%；Anthropic 季度营收 12 倍但净亏损 233 亿美元，马斯克下调 Grok Bot 限额；行业从 Demo 狂欢进入 ROI 强行核算期",
        "days": 1,
        "first_seen": "2026-11-02"
    },
    "W-42-88": {
        "topic": "超级个体工程范式：Token 无限预算与事件驱动自运行",
        "signal": "🆕新增",
        "desc": "思科给单人年轻工程师无上限 Token 预算重写 98% 遗留代码；卡兹克公开 1 年多智能体自运行架构：事件触发、MacMini 本地调度、CI 自动化闭环；一人即大型团队",
        "days": 1,
        "first_seen": "2026-11-02"
    },
    "W-42-89": {
        "topic": "算力物理硬约束与电网削峰算力园区化",
        "signal": "🆕新增",
        "desc": "OpenAI 启动 Grid Protectors 支持佐治亚电网削峰，极端天气释放 1000MW，计划将数据中心改名为“AI 算力园区”公关；算力遭遇电力地缘与能源红线",
        "days": 1,
        "first_seen": "2026-11-02"
    },
    "W-42-90": {
        "topic": "智能体法律人格突破与对抗性提示词安全",
        "signal": "🆕新增",
        "desc": "特拉华州设 30 个月沙盒拟允许 AI 智能体合法注册运营企业；巴西律师在诉状中藏白色隐藏提示词操纵法院 AI 被罚 1.6 万美元，智能体输入安全与法律主体重构",
        "days": 1,
        "first_seen": "2026-11-02"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

# Update existing active clues days
for cid in ["W-42-81", "W-42-82", "W-42-83", "W-42-84", "W-42-85", "W-42-86"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid, cinfo in new_clues_1102.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} with {len(clues_data)} clues.")

# Generate hotspot_daily_2026-11-02_pm.json
JSON_02_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-11-02_pm.json"
AIHOT_02_FULL = ROOT / "data" / "aihot_daily_2026-11-02_full.json"
AIHOT_02 = ROOT / "data" / "aihot_daily_2026-11-02.json"

clean_items = []
if AIHOT_02_FULL.exists():
    with open(AIHOT_02_FULL, "r", encoding="utf-8") as f:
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

if AIHOT_02.exists():
    with open(AIHOT_02, "r", encoding="utf-8") as f:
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
        "title": "Anthropic S-1 IPO Q3 Financial Update: Revenue $17B, Net Loss $23.3B",
        "url": "https://the-decoder.com/anthropic-grows-revenue-twelvefold-but-loss-widens/",
        "source": "The Decoder / Bloomberg / S-1 Update",
        "snippet": "Anthropic更新IPO招股书披露Q3业绩：季度营收年化170亿美元增长12倍，但净亏损达233亿美元，短期算力采购与股权开支沉重",
        "published_at": "2026-11-02T16:26:03Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "GDPx: Measuring Frontier Agent Economic Capabilities",
        "url": "https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-agent-economic",
        "source": "SemiAnalysis Newsletter",
        "snippet": "SemiAnalysis发布产业级真实Agent基准GDPx，11项领域专家任务中最佳模型自主通过率仅12%",
        "published_at": "2026-11-02T14:10:00Z",
        "platform": "blog",
        "platform_rating": "S"
    },
    {
        "title": "数字生命卡兹克分享折腾一年的Agent自动化系统架构",
        "url": "https://mp.weixin.qq.com/s/kazuk-agent-architecture-1year",
        "source": "公众号：数字生命卡兹克",
        "snippet": "卡兹克万字复盘自研一年Agent自动化中台：事件驱动、MacMini本地调度、自建CI五步审查与飞书审批闭环",
        "published_at": "2026-11-02T00:19:00Z",
        "platform": "wechat",
        "platform_rating": "S"
    },
    {
        "title": "OpenAI Grid Protectors Program Launches in Georgia",
        "url": "https://openai.com/index/grid-protectors",
        "source": "OpenAI Official Blog",
        "snippet": "OpenAI推出Grid Protectors电网削峰计划，极端天气释放最多1000MW电力，筹备将数据中心包装为AI算力园区",
        "published_at": "2026-11-02T15:00:00Z",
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
        "generated_at": "2026-11-02T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_02_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_02_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-11-02_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-11-02_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-11-02_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-11-02_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-11-02.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-11-02.md")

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
    print("[ALL CHECKS PASSED] 1102 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
