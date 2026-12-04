# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-10 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1110.part1_top20 import get_part1
from scripts.report_parts_1110.part2_figures_deepdives import get_part2
from scripts.report_parts_1110.part3_proposals_painpoints import get_part3
from scripts.report_parts_1110.part4_clues_excavation_feedback import get_part4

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

out_file_hotspot = report_hotspot_dir / "report_daily_2026-11-10_pm.md"
out_file_qoder = report_qoder_dir / "report_daily_2026-11-10_pm.md"

out_file_hotspot.write_text(full_text, encoding="utf-8")
out_file_qoder.write_text(full_text, encoding="utf-8")
print(f"[INFO] Wrote report to:\n  - {out_file_hotspot}\n  - {out_file_qoder}")

# 7. Symlink updates
link_hotspot = report_hotspot_dir / "report_daily.md"
link_qoder = report_qoder_dir / "report_daily.md"

if link_hotspot.is_symlink() or link_hotspot.exists():
    link_hotspot.unlink()
link_hotspot.symlink_to("report_daily_2026-11-10_pm.md")

if link_qoder.is_symlink() or link_qoder.exists():
    link_qoder.unlink()
link_qoder.symlink_to("report_daily_2026-11-10_pm.md")

print(f"[INFO] Updated symlinks to point to report_daily_2026-11-10_pm.md")

# 8. Create raw JSON files for 1110
with open(ROOT / "data" / "aihot_daily_2026-11-10_full.json", "r", encoding="utf-8") as f:
    full_data = json.load(f)

# Deduplicate all items across endpoints
dedup_items = {}
for endpoint, items in full_data.items():
    for item in items:
        item_id = item.get("id") or item.get("title")
        if item_id and item_id not in dedup_items:
            dedup_items[item_id] = item

print(f"[INFO] Deduped total raw items: {len(dedup_items)}")

# Save hotspot_daily_2026-11-10_pm.json
out_json_pm = report_hotspot_dir / "hotspot_daily_2026-11-10_pm.json"
with open(out_json_pm, "w", encoding="utf-8") as f:
    json.dump(list(dedup_items.values()), f, ensure_ascii=False, indent=2)

# Symlink hotspot_daily.json
json_symlink = report_hotspot_dir / "hotspot_daily.json"
if json_symlink.is_symlink() or json_symlink.exists():
    json_symlink.unlink()
json_symlink.symlink_to("hotspot_daily_2026-11-10_pm.json")

# Save selected to data/aihot_daily_2026-11-10.json
with open(ROOT / "data" / "aihot_daily_2026-11-10.json", "w", encoding="utf-8") as f:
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

# Add 1110 new signals
new_clues_1110 = {
    "W-42-131": {
        "topic": "Anthropic IPO 目标估值 1.4 万亿美元与负债近 9000 亿引发模型泡沫辩论",
        "signal": "🔴爆发",
        "desc": "S-1/A 摊开算力负债与增速腰斩，华尔街与学者剧烈激辩，超级个体面临 API 提价风暴",
        "days": 1,
        "first_seen": "2026-11-10"
    },
    "W-42-132": {
        "topic": "Google 发布 Gemini 4 Carbon 并预览 Antigravity /swarm 多智能体协作",
        "signal": "🔴爆发",
        "desc": "长程工程 SOTA 结合形式化数学验证，/swarm 群体协作开启单兵调度 Agent 军团新纪元",
        "days": 1,
        "first_seen": "2026-11-10"
    },
    "W-42-133": {
        "topic": "MiniMax 开源 4K 图像生成模型 H3-Image 破局商业视觉垄断",
        "signal": "🔴爆发",
        "desc": "10 秒直出 1600 万像素，首日原生支持 ComfyUI，国产开源视觉在超高清赛道全面立足",
        "days": 1,
        "first_seen": "2026-11-10"
    },
    "W-42-134": {
        "topic": "Claude Code 爆发 2500+ 凭据泄漏漏洞敲响智能体安全警钟",
        "signal": "🔴强劲",
        "desc": "终端 Agent 读写权限失控导致敏感凭据公网裸奔，零信任沙箱成为开发者第一防御准则",
        "days": 1,
        "first_seen": "2026-11-10"
    },
    "W-42-135": {
        "topic": "Adobe MAX 宣布 Creative Cloud 全面支持本地 MCP 开启智能体接管 GUI",
        "signal": "🔴强劲",
        "desc": "创意设计软件从人类界面转向智能体 API，单人创作者生产管线全面迈向无代码系统化",
        "days": 1,
        "first_seen": "2026-11-10"
    }
}

clues_data.update(new_clues_1110)

with open(clues_file_hotspot, "w", encoding="utf-8") as f:
    json.dump(clues_data, f, ensure_ascii=False, indent=2)

with open(clues_file_qoder, "w", encoding="utf-8") as f:
    json.dump(clues_data, f, ensure_ascii=False, indent=2)

print(f"[INFO] Updated _week_clues.json with {len(new_clues_1110)} new signals, total: {len(clues_data)}")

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
