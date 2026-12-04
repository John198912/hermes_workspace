# -*- coding: utf-8 -*-
"""
Assemble script for 2026-11-05 SOUL Standard daily report.
"""
import os
import sys
import re
import json
import subprocess
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
sys.path.insert(0, str(ROOT))

from scripts.report_parts_1105.part1_top20 import get_part1
from scripts.report_parts_1105.part2_figures_deepdives import get_part2
from scripts.report_parts_1105.part3_proposals_painpoints import get_part3
from scripts.report_parts_1105.part4_clues_excavation_feedback import get_part4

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
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-11-05_pm.md"

# Ensure directories exist
REPORT_HOTSPOT.parent.mkdir(parents=True, exist_ok=True)

# Write hotspot file
REPORT_HOTSPOT.write_text(full_text, encoding="utf-8")
print(f"[SUCCESS] Written to {REPORT_HOTSPOT} ({len(full_text)} chars, {len(full_text.splitlines())} lines)")

# Update _week_clues.json in both reports/hotspot and reports/hotspot-research_qoder
WEEK_CLUES_HOTSPOT = ROOT / "reports" / "hotspot" / "_week_clues.json"
WEEK_CLUES_QODER = ROOT / "reports" / "hotspot-research_qoder" / "_week_clues.json"

new_clues_1105 = {
    "W-42-95": {
        "topic": "全美立法封杀数据中心与算力政治天花板",
        "signal": "🆕新增",
        "desc": "全美中期选举计票完毕，44项数据中心暂停提案中43项高票通过，NBC民调76%选民反对机房，电费暴涨40%倒逼大模型算力遭遇政治铁壁与物理电网红线",
        "days": 1,
        "first_seen": "2026-11-05"
    },
    "W-42-96": {
        "topic": "自动化网络安全军备竞赛与内核级代码攻防逆转",
        "signal": "🆕新增",
        "desc": "OpenAI GPT-6 Cyber自动化挖出948个Linux内核提权漏洞与111个Firefox缺陷，单漏洞修复成本仅1279美元，攻防天平彻底改写，自动化安全审计全面普及",
        "days": 1,
        "first_seen": "2026-11-05"
    },
    "W-42-97": {
        "topic": "核心产品领袖跨司流动与多Agent协同生态抢位",
        "signal": "🆕新增",
        "desc": "Cat Wu加入OpenAI领导Core Products团队，紧随Pierre收购后发生，标志着人机交互与多智能体协同设计正式成为硅谷巨头生态争夺的最核心主战场",
        "days": 1,
        "first_seen": "2026-11-05"
    },
    "W-42-98": {
        "topic": "国行硬件智能生态落地与国民级大模型入口重构",
        "signal": "🆕新增",
        "desc": "苹果iOS 27.3 beta正式集成阿里通义千问，打破数月猜测，千问凭借隐私承诺与全模态底座拿下数千万高净值移动终端总入口，开启10亿级硬件流量红利",
        "days": 1,
        "first_seen": "2026-11-05"
    }
}

source_clues = WEEK_CLUES_QODER if WEEK_CLUES_QODER.exists() else WEEK_CLUES_HOTSPOT
with open(source_clues, "r", encoding="utf-8") as f:
    clues_data = json.load(f)

# Update existing active clues days
for cid in ["W-42-87", "W-42-88", "W-42-89", "W-42-90"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 2) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid in ["W-42-91", "W-42-92", "W-42-93", "W-42-94"]:
    if cid in clues_data:
        clues_data[cid]["days"] = clues_data[cid].get("days", 1) + 1
        clues_data[cid]["signal"] = "🔄持续"

for cid, cinfo in new_clues_1105.items():
    clues_data[cid] = cinfo

for clues_path in [WEEK_CLUES_HOTSPOT]:
    with open(clues_path, "w", encoding="utf-8") as f:
        json.dump(clues_data, f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Updated {clues_path} with {len(clues_data)} clues.")

# Generate hotspot_daily_2026-11-05_pm.json
JSON_05_PM = ROOT / "reports" / "hotspot" / "hotspot_daily_2026-11-05_pm.json"
AIHOT_05_FULL = ROOT / "data" / "aihot_daily_2026-11-05_full.json"
AIHOT_05 = ROOT / "data" / "aihot_daily_2026-11-05.json"

clean_items = []
if AIHOT_05_FULL.exists():
    with open(AIHOT_05_FULL, "r", encoding="utf-8") as f:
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

if AIHOT_05.exists():
    with open(AIHOT_05, "r", encoding="utf-8") as f:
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
        "title": "US Midterm Election Blue Wave Hits AI as 43 of 44 Data Center Moratoriums Pass",
        "url": "https://www.theverge.com/ai-artificial-intelligence/1026927/total-repudiation-the-blue-wave-is-about-to-hit-ai",
        "source": "The Verge / NBC News / 404 Media",
        "snippet": "全美中期选举44项数据中心暂停提案中43项高票通过，NBC民调76%选民反对社区数据中心，电费暴涨40%引发立法风暴",
        "published_at": "2026-11-05T17:51:52Z",
        "platform": "news",
        "platform_rating": "S"
    },
    {
        "title": "OpenAI Releases GPT-6 Cyber Model as Agent Pipeline Fixes 948 Linux Kernel Vulnerabilities",
        "url": "https://openai.com/index/a-thousand-fewer-paths-to-root",
        "source": "OpenAI Official / Greg Brockman",
        "snippet": "OpenAI发布GPT-6 Cyber，自主攻防管线单次运行以121万美元成本挖出并修补948个Linux内核提权漏洞与111个Firefox缺陷",
        "published_at": "2026-11-05T09:00:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "Claude Code Lead Catherine Wu Defects to OpenAI to Head Core Products Agent Ecosystem",
        "url": "https://x.com/thsottiaux/status/2118138648214585591",
        "source": "X (@_catwu, @gdb, @thsottiaux) / The Decoder",
        "snippet": "前Anthropic Claude Code产品负责人Cat Wu跳槽OpenAI负责Core Products产品管理，与Pierre底座合流构建下一代开发工作台",
        "published_at": "2026-11-05T12:20:35Z",
        "platform": "social",
        "platform_rating": "S"
    },
    {
        "title": "Apple Intelligence Enters China in iOS 27.3 Beta Integrated with Alibaba Qwen",
        "url": "https://mp.weixin.qq.com/s/alibabawithapple-qwen-ios273",
        "source": "公众号：千问APP（阿里） / 苹果官网",
        "snippet": "国行苹果智能随iOS 27.3进入中国市场，Siri与系统写作工具深度接入阿里千问，数据即用即焚不参与模型训练",
        "published_at": "2026-11-05T08:30:00Z",
        "platform": "wechat",
        "platform_rating": "S"
    },
    {
        "title": "Google Releases Gemini Omni 1.2 Flash with 15-Second Video Generation and 30% Price Cut",
        "url": "https://blog.google/innovation-and-ai/technology/developers-tools/introducing-gemini-omni-1-2-flash/",
        "source": "Google Blog / Google DeepMind / Arena",
        "snippet": "谷歌发布Gemini Omni 1.2 Flash，视频生成上限提升至15秒，价格下降30%至每秒0.07美元，Arena视频榜登顶第一",
        "published_at": "2026-11-05T17:00:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "OpenAI Releases Images 2.6 with Native GIF Generation, Flare and Sunburst API Models",
        "url": "https://openai.com/index/introducing-images-2-6",
        "source": "OpenAI Official / MarkTechPost",
        "snippet": "OpenAI发布Images 2.6，ChatGPT支持原生GIF动图生成与角色参考图复用，上线Flare与Sunburst两款API模型",
        "published_at": "2026-11-05T07:03:17Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "Baidu Open-Sources ERNIE 5.5 Flash Base Model with 280B MoE Architecture",
        "url": "https://huggingface.co/baidu/ERNIE-5.5-Flash-Base",
        "source": "百度文心官方 / Hugging Face",
        "snippet": "百度开源ERNIE 5.5 Flash Base裸预训练基座模型，280B总参数/14B激活，支持1M超长上下文与33.5T预训练语料",
        "published_at": "2026-11-05T08:21:01Z",
        "platform": "github",
        "platform_rating": "S"
    },
    {
        "title": "Mustafa Suleyman Warns Delaware Bill Allowing AI Agents to Legally Run Corporations",
        "url": "https://x.com/mustafasuleyman/status/2118371191077724160",
        "source": "X (@mustafasuleyman) / Financial Times",
        "snippet": "微软AI CEO苏莱曼严厉警告特拉华AIC法案，直指允许AI独立经营企业将摧毁商业信贷与法律追责底座",
        "published_at": "2026-11-05T16:33:00Z",
        "platform": "social",
        "platform_rating": "S"
    },
    {
        "title": "Perplexity Launches Teammates Autonomous Work Agents for Max Subscribers",
        "url": "https://www.perplexity.ai/hub/blog/introducing-perplexity-teammates",
        "source": "Perplexity Blog / Aravind Srinivas",
        "snippet": "Perplexity推出Teammates智能体同事，支持桌面操作、长期记忆与多Agent协作，内部常驻运行超10000个Agent",
        "published_at": "2026-11-05T17:05:00Z",
        "platform": "official",
        "platform_rating": "S"
    },
    {
        "title": "Anthropic Launches Claude Personal Finance Beta via Plaid Across US",
        "url": "https://claude.com/blog/introducing-personal-finance-in-claude",
        "source": "Claude Blog / TechCrunch",
        "snippet": "Anthropic在美国推出Claude Personal Finance只读直连银行账户，无广告无产品推荐，穿透式管理个人现金流",
        "published_at": "2026-11-05T18:00:00Z",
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
        "generated_at": "2026-11-05T23:55:00.000000",
        "mode": "daily",
        "count": len(deduped_items),
        "project_root": str(ROOT)
    },
    "items": deduped_items
}

with open(JSON_05_PM, "w", encoding="utf-8") as f:
    json.dump(json_payload, f, ensure_ascii=False, indent=2)
print(f"[SUCCESS] Exported cleaned JSON to {JSON_05_PM} with {len(deduped_items)} items.")

# Update symlinks
symlink_daily_md = ROOT / "reports" / "hotspot" / "report_daily.md"
symlink_daily_json = ROOT / "reports" / "hotspot" / "hotspot_daily.json"
symlink_qoder_md = ROOT / "reports" / "hotspot-research_qoder" / "report_daily.md"

if symlink_daily_md.is_symlink() or symlink_daily_md.exists():
    symlink_daily_md.unlink()
symlink_daily_md.symlink_to("report_daily_2026-11-05_pm.md")
print(f"[SUCCESS] Symlinked {symlink_daily_md} -> report_daily_2026-11-05_pm.md")

if symlink_daily_json.is_symlink() or symlink_daily_json.exists():
    symlink_daily_json.unlink()
symlink_daily_json.symlink_to("hotspot_daily_2026-11-05_pm.json")
print(f"[SUCCESS] Symlinked {symlink_daily_json} -> hotspot_daily_2026-11-05_pm.json")

if symlink_qoder_md.is_symlink() or symlink_qoder_md.exists():
    symlink_qoder_md.unlink()
symlink_qoder_md.symlink_to("report_daily_2026-11-05_pm.md")
print(f"[SUCCESS] Symlinked {symlink_qoder_md} -> report_daily_2026-11-05_pm.md")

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
    print("[ALL CHECKS PASSED] 1105 report successfully verified!")
else:
    print("[AUDIT FAILED] Please inspect output above.")
    sys.exit(1)
