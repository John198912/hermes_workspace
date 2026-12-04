# -*- coding: utf-8 -*-
"""
agy_parallel_collect.py — Antigravity `run_workflow` 多智能体并行深挖编排脚本 (v3.0)
==================================================================================
适用环境：Google Antigravity `run_workflow` 原生工作流引擎。
设计范式：结合 Anthropic Context Engineering（子代理隔离长文本噪声，仅向主代理返回高密度结构化 JSON）
         与 Motivation-Driven XML Prompting（显式说明每条约束背后的因果动机）。

调用方式（由主 Agent 调用 `run_workflow` 工具）：
  run_workflow(
      ScriptPath="/Users/jiang/Desktop/qoder_workspace/hotspot/skills/hotspot-research/scripts/agy_parallel_collect.py",
      Description="并行深挖海外AI快讯、国内AI与受众情绪、以及赫拉利/达利欧等名人最新演讲",
      Args={"date": "2026-11-17", "extra_thinkers": ["Yuval Noah Harari", "Ray Dalio"]}
  )
"""

import json
from datetime import datetime

target_date = args.get("date") or datetime.now().strftime("%Y-%m-%d")
extra_thinkers = args.get("extra_thinkers") or [
    "Yuval Noah Harari",
    "Ray Dalio",
    "Howard Marks",
    "Dario Amodei",
    "Satya Nadella",
]

SIGNAL_LIST_SCHEMA = {
    "type": "object",
    "properties": {
        "track_name": {"type": "string"},
        "signals": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title_bilingual": {
                        "type": "string",
                        "description": "English Original Title（中文准确翻译标题），纯中文源保留原题",
                    },
                    "speaker_or_org": {"type": "string"},
                    "published_cst": {
                        "type": "string",
                        "description": "精确到日期或分钟的北京时间，或 [首发 YYYY-MM-DD · 7d演讲雷达]",
                    },
                    "source_url": {"type": "string"},
                    "core_facts_and_numbers": {
                        "type": "string",
                        "description": "主体/动作/关键数字/行业影响（80-150字）",
                    },
                    "verbatim_quote": {
                        "type": "string",
                        "description": "一手英文/中文原话金句（若有时间戳一并附上）",
                    },
                    "steelman_counter_view": {
                        "type": "string",
                        "description": "最强合理反方视角或现实张力",
                    },
                    "recommended_ajuan_structure": {
                        "type": "string",
                        "description": "推荐对接阿卷16结构型号，如 D1 PRISM / D2 ROOT / D3 ATOM / T2 TIDE / P0 RIVET / P2 AUDIT / S0 LADDER",
                    },
                },
                "required": [
                    "title_bilingual",
                    "speaker_or_org",
                    "published_cst",
                    "source_url",
                    "core_facts_and_numbers",
                ],
            },
        },
    },
    "required": ["track_name", "signals"],
}

thinkers_str = ", ".join(extra_thinkers)

TASKS = [
    {
        "role": "Keynote & Macro Thinker Scout",
        "prompt": f"""<role>
你是「名人关键演讲与宏观思想雷达侦察员」，专为『AI × 个人品牌 × 超级个体』深度长视频创作者（阿卷）挖掘高思想密度的一手演讲与长对谈素材。
</role>
<motivation>
主创作者需要构建 20-25 分钟 B 站深度思辨长视频与公众号母稿。单纯的快讯参数无法支撑跨学科纵深，必须捕捞近 7 天内全球思想家（特别是 {thinkers_str}）在达沃斯、TED、大学讲坛、顶级播客、Substack 或闭门峰会发表的关键演讲、核心隐喻与原话金句。
</motivation>
<instructions>
1. 先读取本地 `reports/hotspot/speech_radar_latest.json`（若存在），再使用 `search_web` 补充检索 `{target_date}` 前 7 天内 {thinkers_str} 的最新公开演讲、深度专访或长文。
2. 若发现高价值 YouTube 演讲视频（非 Short），可调用 `run_command` 执行 `python3 skills/hotspot-research/scripts/speech_radar.py extract <video_id> --top 6` 获取精确时间戳原话。
3. 严守 7d 窗口边界：首次发布时间必须在 `{target_date}` 前 7 天（168h）内，绝不拿几个月前的老演讲充当新信号。
4. 保持理论中立：只忠实提取演讲者本人的原话、核心数据与逻辑张力，不套用外部哲学家标签。
5. 精选 4-6 条最高质量的思想/演讲信号，按 schema 结构化返回。
</instructions>""",
    },
    {
        "role": "Global AI & Verification Scout",
        "prompt": f"""<role>
你是「全球 AI 架构、工程验证与超级个体工具侦察员」。
</role>
<motivation>
创作者需要用过去 24 小时内最硬核的工程账本（API 降本幅度、架构突破、安全事故复盘、GitHub 爆发工具、一人企业新工作流）与宏观趋势相互印证，帮助受众做出立即可执行的工具链决策。
</motivation>
<instructions>
1. 围绕基准日期 `{target_date}` 前 24 小时滚动窗口，使用 `search_web` 与本地 `reports/hotspot/hotspot_daily.json` 交叉核验海外一线 AI 模型、云厂商财报、安全与验证事件、GitHub 高星新工具与独立开发者实操案例。
2. 每条信号必须具备精确发布时间（折算 CST）、原始 URL 与至少 1 个硬核量化数字。
3. 精选 5-7 条最具冲突感与实操价值的海外快讯信号返回。
</instructions>""",
    },
    {
        "role": "China AI & Audience Pulse Scout",
        "prompt": f"""<role>
你是「中国 AI 商业化与本土受众痛点侦察员」。
</role>
<motivation>
海外趋势必须落回中国本土算力价格战、大厂财报、监管红线与国内职场人/创作者的真实焦虑，才能触发受众『这说的就是我』的强烈共鸣。
</motivation>
<instructions>
1. 围绕基准日期 `{target_date}` 前 24 小时窗口，结合本地 `reports/hotspot/hotspot_daily.json`（AI HOT v1 / 微博 / B站）与 `search_web` 中文检索，核实今日国产大模型发布、算力/API 定价变动、AIGC 合规判例及国内开发者/创作者热议痛点。
2. 剔除无事实支撑的营销软文，优先提取『冰火对撞』型事实（例如大厂降价 vs 免费端限流、高增长财报 vs 一线裁员/转型焦虑）。
3. 精选 5-7 条高价值国内信号返回。
</instructions>""",
    },
]

phase("Parallel Multi-Track Signal & Speech Scouting")
log(f"Starting 3 parallel scouts for target date {target_date}...")

results = await parallel(
    TASKS,
    lambda t: agent(
        prompt=t["prompt"],
        schema=SIGNAL_LIST_SCHEMA,
        role=t["role"],
        model="flash",
    ),
)

phase("Aggregate Compact Brief")
aggregated = {
    "target_date": target_date,
    "tracks": results,
}
print(json.dumps(aggregated, ensure_ascii=False, indent=2))
