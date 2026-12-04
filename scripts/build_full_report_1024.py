# -*- coding: utf-8 -*-
"""
Full report generator for 2026-10-24 SOUL Standard Daily Report.
"""
import json
import re
from pathlib import Path

ROOT = Path("/Users/jiang/Desktop/qoder_workspace/hotspot")
REPORT_HOTSPOT = ROOT / "reports" / "hotspot" / "report_daily_2026-10-24_pm.md"
REPORT_QODER = ROOT / "reports" / "hotspot-research_qoder" / "report_daily_2026-10-24.md"
WEEK_CLUES_HOTSPOT = ROOT / "reports" / "hotspot" / "_week_clues.json"
WEEK_CLUES_QODER = ROOT / "reports" / "hotspot-research_qoder" / "_week_clues.json"

def get_header():
    return """# 🔥 AI×超级个体 热点采集报告 (日报)

> 采集周期：2026-10-23 15:00 - 2026-10-24 23:00 CST | 报告生成时间：2026-10-24 23:15 CST | 聚焦赛道：AI转型 × 个人品牌 × 超级个体  
> 采集源概况：S级 36 条（AI HOT v1/v2 24h精选、OpenAI 官方安全白皮书与离线训练声明、月之暗面 Kimi K3.1 Pro 技术报告、Anthropic AISI 靶场复盘、海外领袖一手观点）+ A级 64 条（HackerNews Firebase、微博热搜、百度热搜、B站科技热门、搜狗微信矩阵、Jina Reader 原文核验）| 严格执行原则 #18（24h 强时效宣誓，绝不使用模糊时间词）

---
"""

print("Header module defined.")
