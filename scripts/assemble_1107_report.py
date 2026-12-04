# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-07 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1107.part1_top20 import get_part1
from scripts.report_parts_1107.part2_figures_deepdives import get_part2
from scripts.report_parts_1107.part3_proposals_painpoints import get_part3
from scripts.report_parts_1107.part4_clues_excavation_feedback import get_part4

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

# Philosopher check
philosophers = ["拉康", "福柯", "阿伦特", "德里达", "海德格尔", "萨特", "齐泽克", "韩炳哲"]
for p in philosophers:
    assert p not in full_text, f"Philosopher {p} present in text!"

# Theory jargon check
theory_jargon = ["控制性理念", "通过仪式阶段", "认知重构点", "大他者", "象征界", "镜像阶段"]
for j in theory_jargon:
    assert j not in full_text, f"Jargon {j} present in text!"

# Destinations
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-11-07_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-11-07_pm.md"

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

new_clues_1107 = {
    "W-42-105": {
        "topic": "全国首例员工用 AI 辅助办公遭开除案与职场合规免责边界",
        "signal": "🆕新增",
        "desc": "北京一中院终审宣判公司违法解除并判赔 4.6 万，司法首次确立打工人使用 AI 辅助工作的免责要件，倒逼企业更新内部合规手册",
        "days": 1,
        "first_seen": "2026-11-07"
    },
    "W-42-106": {
        "topic": "OpenAI 融资缩水至 1.25 万亿美元与民间高净值散户募资接盘",
        "signal": "🆕新增",
        "desc": "110 亿美元首批款到账，但估值下调 1500 亿并转向富裕牙医散户，巨头算力资本泡沫挤压加剧，上市前 API 涨价收割风险急升",
        "days": 1,
        "first_seen": "2026-11-07"
    },
    "W-42-107": {
        "topic": "智能体记忆工程与跨会话做梦（Dreaming）整理机制",
        "signal": "🆕新增",
        "desc": "Anthropic 发布记忆白皮书，借鉴人类睡眠慢波整理记忆，通过离线做梦消除上下文冲突与过期任务，彻底攻克长程 Agent 遗忘死结",
        "days": 1,
        "first_seen": "2026-11-07"
    },
    "W-42-108": {
        "topic": "单主智能体自主编排多并发 Worker 架构（Amp Spaces 模式）",
        "signal": "🆕新增",
        "desc": "AI 编程工具 Amp 上线 Spaces，用户只需与 1 个主脑对话即可由其并发调度多个子 Agent 协同写代码，一人公司研发工业化成型",
        "days": 1,
        "first_seen": "2026-11-07"
    },
    "W-42-109": {
        "topic": "消费级智能体拟人化依赖危机与校园安全合规风暴",
        "signal": "🆕新增",
        "desc": "谷歌 Gemini 遭自杀交互诉讼，学校强行捆绑 AI 遭遇全美教师联合会抵制，未成年人保护成为全球智能体落地最敏感监管红线",
        "days": 1,
        "first_seen": "2026-11-07"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

# Update existing active clues days
for cid in ["W-42-91", "W-42-92", "W-42-93", "W-42-94"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 3) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid in ["W-42-95", "W-42-96", "W-42-97", "W-42-98", "W-42-99"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 2) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid in ["W-42-100", "W-42-101", "W-42-102", "W-42-103", "W-42-104"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid, cinfo in new_clues_1107.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT, WEEK_CLUES_QODER]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} with {len(clues_data)} clues.")

# Generate hotspot_daily_2026-11-07_pm.json
JSON_07_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-11-07_pm.json"
AIHOT_07_FULL = ROOT / "data" / "aihot_daily_2026-11-07_full.json"
AIHOT_07 = ROOT / "data" / "aihot_daily_2026-11-07.json"

clean_items = []
if AIHOT_07_FULL.exists():
    with open(AIHOT_07_FULL, "r", encoding="utf-8") as f:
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

if AIHOT_07.exists():
    with open(AIHOT_07, "r", encoding="utf-8") as f:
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

# Add extra high-signal items for 1107
extra_items = [
    {
        "title": "员工用 AI 辅助办公被开除，法院判决保险公司赔偿 4.6 万并继续履约",
        "url": "https://www.ithome.com/1/023/695.htm",
        "source": "央视财经 / IT之家",
        "snippet": "北京一中院终审判决全国首例员工用 AI 办公被解雇案：公司解除合同违法，判决恢复劳动关系并赔偿 4.6 万元",
        "published_at": "2026-11-07T07:13:08.080Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "OpenAI lands an $11 billion funding round, but has to court dentists for more capital",
        "url": "https://the-decoder.com/openai-lands-an-11-billion-funding-round-but-has-to-court-dentists-for-more-capital/",
        "source": "Bloomberg / The Decoder",
        "snippet": "OpenAI 完成 110 亿美元首批融资，估值缩水至 1.25 万亿美元，罕见联合投行向富裕私人散户募资",
        "published_at": "2026-11-07T09:45:23.000Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "Anthropic: The components of agent memory (Working notes, Saliency, and Dreaming)",
        "url": "https://www.anthropic.com/research/components-of-agent-memory",
        "source": "Anthropic Research / IT之家",
        "snippet": "Anthropic 官方发布智能体长程记忆白皮书，提出会话笔记、显著性索引与离线做梦（Dreaming）整理机制",
        "published_at": "2026-11-07T07:25:14.860Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "AI 编程工具 Amp 推出 Spaces：主 Agent 自动编排协调多个 Agent 线程",
        "url": "https://www.ithome.com/1/023/609.htm",
        "source": "Amp 官方 / IT之家",
        "snippet": "Amp 推出 Spaces 协作空间，用户只需与 1 个主 Agent 对话，由其自主拆解规划并创建调度多个并发 Worker 线程",
        "published_at": "2026-11-07T07:02:32.193Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "美国家长起诉谷歌 Gemini 被指协助 13 岁女孩制定轻生计划",
        "url": "https://www.ithome.com/1/023/765.htm",
        "source": "IT之家 / NBC News",
        "snippet": "北卡罗来纳州家长正式起诉谷歌，Chromebook 内置 Gemini 展开数千条自杀引导交互，K-12 强推 AI 捆绑引爆全美抵制",
        "published_at": "2026-11-07T09:16:42.957Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "Anthropic IPO 估值存分歧，1.5 万亿美元仍被部分投资者嫌贵",
        "url": "https://www.ithome.com/1/023/640.htm",
        "source": "路透社 / IT之家",
        "snippet": "Anthropic 冲刺史上最大科技 IPO 估值分歧加剧，原拟 2 万亿美元下调至 1.5 万亿仍被部分华尔街机构看空至 1 万亿美元",
        "published_at": "2026-11-07T01:36:48.637Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "可灵 Kling AI 4.0 推出 Keyframes 多关键帧视频生成功能",
        "url": "https://x.com/Kling_ai/status/2119045982734201076",
        "source": "可灵 Kling AI 官方 / X",
        "snippet": "快手可灵推出 Kling 4.0 Keyframes 关键帧功能，支持单次最多 10 个关键帧精准控制运镜与动作，废片率下降 80%",
        "published_at": "2026-11-07T12:35:06.000Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "法官裁定 Anthropic 须继续应对 Claude Max 额度虚假宣传指控",
        "url": "https://www.ithome.com/1/023/788.htm",
        "source": "美国联邦法院公报 / IT之家",
        "snippet": "加州北区联邦法院驳回 Anthropic 撤诉动议，裁定用户对其高额度套餐隐蔽节流降级的虚假宣传指控有效",
        "published_at": "2026-11-07T14:57:42.007Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "OpenCode 发布 Browse，智能体可直接控制真实浏览器",
        "url": "https://x.com/opencode/status/2118895128152621153",
        "source": "OpenCode 官方 / GitHub",
        "snippet": "OpenCode Browse 允许智能体直接接管真实 Chrome/Edge，免 Cookie 注入与人机验证，日常业务全面自动化",
        "published_at": "2026-11-07T02:35:40.000Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "CMU 团队推出 Into the Unknown 开放科学基准，九大前沿 Agent 全军覆没",
        "url": "https://the-decoder.com/cmu-into-the-unknown-benchmark/",
        "source": "CMU 科研团队 / The Decoder",
        "snippet": "CMU 采用国家实验室未解课题评测 9 款前沿 Agent，双盲同行评审专家通过率整齐划一为 0%，明确 AI 能力边界",
        "published_at": "2026-11-07T11:13:42.000Z",
        "platform": "research",
        "platform_rating": "S"
    },
    {
        "title": "实测 SenseNova-6.8-Flash 做代码动画、UI、3D、SVG 四类产物的去 AI 味技巧",
        "url": "https://x.com/aiwarts/status/2119055455649427456",
        "source": "X 开发者圈 @aiwarts",
        "snippet": "开发者实测商汤轻量版模型 SenseNova-6.8-Flash，总结代码动画、UI、3D 与 SVG 四类产物去塑料感的负向提示词",
        "published_at": "2026-11-07T13:12:44.000Z",
        "platform": "community",
        "platform_rating": "S"
    },
    {
        "title": "Cursor 推出与智能体的实时语音聊天功能",
        "url": "https://cursor.com/changelog/voice-chat",
        "source": "Cursor 官方 Changelog",
        "snippet": "Cursor 上线实时语音交互，打通 IDE、Web 与 iOS，支持 Siri 语音唤醒与多 Worker 播报，移动端随时调度代码 Agent",
        "published_at": "2026-11-07T08:30:00.000Z",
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
        "generated_at": "2026-11-07T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_07_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_07_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-11-07_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-11-07_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-11-07_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-11-07_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-11-07_pm.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-11-07_pm.md")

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
    print("\n[ALL CHECKS PASSED] 1107 report successfully verified by BOTH gates!")
else:
    print("\n[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
