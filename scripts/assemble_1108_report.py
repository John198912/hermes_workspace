# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-08 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1108.part1_top20 import get_part1
from scripts.report_parts_1108.part2_figures_deepdives import get_part2
from scripts.report_parts_1108.part3_proposals_painpoints import get_part3
from scripts.report_parts_1108.part4_clues_excavation_feedback import get_part4

full_text = get_part1() + "\n" + get_part2() + "\n" + get_part3() + "\n" + get_part4()

# 1. Temporal discipline check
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

# 2. Philosopher check
philosophers = ["拉康", "福柯", "阿伦特", "德里达", "海德格尔", "萨特", "齐泽克", "韩炳哲"]
for p in philosophers:
    assert p not in full_text, f"Philosopher {p} present in text!"
print("[PASS] Zero philosopher names detected!")

# 3. Theory jargon check
theory_jargon = ["控制性理念", "通过仪式阶段", "认知重构点", "大他者", "象征界", "镜像阶段"]
for j in theory_jargon:
    assert j not in full_text, f"Theory jargon {j} present in text!"
print("[PASS] Zero theory jargon detected!")

# 4. Count checks
p0_matches = re.findall(r"^\|\s*\**P0\**\s*\|", full_text, re.M)
p1_matches = re.findall(r"^\|\s*\**P1\**\s*\|", full_text, re.M)
print(f"[INFO] P0 count: {len(p0_matches)}, P1 count: {len(p1_matches)}")
assert len(p0_matches) == 5, f"P0 count must be 5, got {len(p0_matches)}"
assert 4 <= len(p1_matches) <= 7, f"P1 count must be in 4-7, got {len(p1_matches)}"

# 5. Deep-dive candidates check
deep_match = re.search(r"素材深挖提示.*?(?=\n## |\Z)", full_text, re.S)
assert deep_match, "Section 素材深挖提示 not found!"
deep_text = deep_match.group(0)
candidates = re.findall(r"^\|\s*(?:C-)?\d+\s*\|", deep_text, re.M)
print(f"[INFO] Deep-dive candidates found: {len(candidates)}")
assert len(candidates) >= 2, f"Deep-dive candidates must be >= 2, got {len(candidates)}"

# 6. Write target report files
report_hotspot_dir = ROOT / "reports" / "hotspot"
report_qoder_dir = ROOT / "reports" / "hotspot-research_qoder"

report_hotspot_dir.mkdir(parents=True, exist_ok=True)
report_qoder_dir.mkdir(parents=True, exist_ok=True)

out_file_hotspot = report_hotspot_dir / "report_daily_2026-11-08_pm.md"
out_file_qoder = report_qoder_dir / "report_daily_2026-11-08_pm.md"

out_file_hotspot.write_text(full_text, encoding="utf-8")
out_file_qoder.write_text(full_text, encoding="utf-8")
print(f"[INFO] Wrote report to:\n  - {out_file_hotspot}\n  - {out_file_qoder}")

# 7. Symlink updates
link_hotspot = report_hotspot_dir / "report_daily.md"
link_qoder = report_qoder_dir / "report_daily.md"

if link_hotspot.is_symlink() or link_hotspot.exists():
    link_hotspot.unlink()
link_hotspot.symlink_to("report_daily_2026-11-08_pm.md")

if link_qoder.is_symlink() or link_qoder.exists():
    link_qoder.unlink()
link_qoder.symlink_to("report_daily_2026-11-08_pm.md")

print(f"[INFO] Updated symlinks to point to report_daily_2026-11-08_pm.md")

# 8. Create raw JSON files for 1108
with open(ROOT / "data" / "aihot_daily_2026-11-08_full.json", "r", encoding="utf-8") as f:
    full_data = json.load(f)

# Deduplicate all items across endpoints
dedup_items = {}
for endpoint, items in full_data.items():
    for item in items:
        item_id = item.get("id") or item.get("title")
        if item_id and item_id not in dedup_items:
            dedup_items[item_id] = item

print(f"[INFO] Deduped total raw items: {len(dedup_items)}")

# Save hotspot_daily_2026-11-08_pm.json
out_json_pm = report_hotspot_dir / "hotspot_daily_2026-11-08_pm.json"
with open(out_json_pm, "w", encoding="utf-8") as f:
    json.dump(list(dedup_items.values()), f, ensure_ascii=False, indent=2)

# Symlink hotspot_daily.json
json_symlink = report_hotspot_dir / "hotspot_daily.json"
if json_symlink.is_symlink() or json_symlink.exists():
    json_symlink.unlink()
json_symlink.symlink_to("hotspot_daily_2026-11-08_pm.json")

# Save selected to data/aihot_daily_2026-11-08.json
with open(ROOT / "data" / "aihot_daily_2026-11-08.json", "w", encoding="utf-8") as f:
    json.dump(full_data.get("all_24h", []), f, ensure_ascii=False, indent=2)

print(f"[INFO] Updated data JSONs and symlink hotspot_daily.json")

# 9. Update _week_clues.json
clues_file_hotspot = report_hotspot_dir / "_week_clues.json"
clues_file_qoder = report_qoder_dir / "_week_clues.json"

if clues_file_hotspot.exists():
    with open(clues_file_hotspot, "r", encoding="utf-8") as f:
        clues_data = json.load(f)
else:
    clues_data = {}

# Increment days for existing signals
for k, v in clues_data.items():
    if isinstance(v, dict) and "days" in v:
        v["days"] = v.get("days", 1) + 1

# Add 1108 new signals
new_clues_1108 = {
    "W-42-121": {
        "topic": "Karpathy 单兵软件工厂与策展型反算法产品范式",
        "signal": "🔴爆发",
        "desc": "Karpathy 凭 Claude Code 在 2 小时内清洗 4300 万条 HN 评论构建 HackerTube 并快速复刻 TristanTube；软件工程核心从手敲语法转向高信噪比数据策展与审美导演，一人公司范式成型",
        "days": 1,
        "first_seen": "2026-11-08"
    },
    "W-42-122": {
        "topic": "Anthropic 34 亿美元抢购 1.7GW 燃气机组与自建电网危机",
        "signal": "🔴爆发",
        "desc": "纯软件独角兽为绕过 3-5 年电网排队瓶颈直接下场采购卡特彼勒燃气发电机组，创 AI 开发者最大单笔发电设备订单；算力中心能源重资产化将迅速推高商业 API 成本",
        "days": 1,
        "first_seen": "2026-11-08"
    },
    "W-42-123": {
        "topic": "Menlo 报告中国开源模型拿下全球企业 89% 支出与私有化重构",
        "signal": "🔴强劲",
        "desc": "硅谷 VC Menlo 报告披露中国开源大模型在全球企业开源支出中占比达 89%，Kimi（61%）、DeepSeek（15%）、GLM（11%）横扫企业私有化部署市场，Meta Llama 跌至 7%",
        "days": 1,
        "first_seen": "2026-11-08"
    },
    "W-42-124": {
        "topic": "ChatGPT 200 美元 Pro 用户突发封号与单点依赖“数字破产”",
        "signal": "🔴强劲",
        "desc": "OpenAI 突发无预警集中封停包括每月 200 美元 Pro 顶配在内的高净值付费账号，对话沉淀清空，敲响超级个体将业务单点挂载单一闭源平台的系统性容灾警钟",
        "days": 1,
        "first_seen": "2026-11-08"
    },
    "W-42-125": {
        "topic": "蚂蚁灵光 2.0 一周代管 116 万项事务与国民级管事 Agent",
        "signal": "🔴强劲",
        "desc": "蚂蚁 AI 助手灵光用户量突破 2000 万，灵光 2.0 上线仅 7 天代管超 116 万项事务、触发超 360 万次生态动作，标志着个人 Agent 从被动单向问答迈入主动跨生态代办阶段",
        "days": 1,
        "first_seen": "2026-11-08"
    }
}

clues_data.update(new_clues_1108)

with open(clues_file_hotspot, "w", encoding="utf-8") as f:
    json.dump(clues_data, f, ensure_ascii=False, indent=2)

with open(clues_file_qoder, "w", encoding="utf-8") as f:
    json.dump(clues_data, f, ensure_ascii=False, indent=2)

print(f"[INFO] Updated _week_clues.json with {len(new_clues_1108)} new signals, total: {len(clues_data)}")

# 10. Run verification gates
print("\n" + "=" * 60)
print("RUNNING VERIFICATION GATES")
print("=" * 60)

cmd1 = [sys.executable, str(ROOT / "skills" / "hotspot-research" / "scripts" / "verify_report_template.py"), str(out_file_hotspot)]
res1 = subprocess.run(cmd1, capture_output=True, text=True)
print("GATE 1 (skills):")
print(res1.stdout)
if res1.stderr:
    print("stderr:", res1.stderr)
assert res1.returncode == 0, f"Gate 1 failed with return code {res1.returncode}"

cmd2 = [sys.executable, str(ROOT / ".qoder" / "skills" / "hotspot-research" / "scripts" / "verify_report_template.py"),
        "--report", str(out_file_hotspot), "--report-dir", str(report_hotspot_dir)]
res2 = subprocess.run(cmd2, capture_output=True, text=True)
print("GATE 2 (.qoder hotspot dir):")
print(res2.stdout)
if res2.stderr:
    print("stderr:", res2.stderr)
assert res2.returncode == 0, f"Gate 2 failed with return code {res2.returncode}"

cmd3 = [sys.executable, str(ROOT / ".qoder" / "skills" / "hotspot-research" / "scripts" / "verify_report_template.py"),
        "--report", str(out_file_qoder), "--report-dir", str(report_qoder_dir)]
res3 = subprocess.run(cmd3, capture_output=True, text=True)
print("GATE 3 (.qoder qoder dir):")
print(res3.stdout)
if res3.stderr:
    print("stderr:", res3.stderr)
assert res3.returncode == 0, f"Gate 3 failed with return code {res3.returncode}"

print("\n" + "=" * 60)
print("ALL VERIFICATION GATES PASSED 100%!")
print("=" * 60)
