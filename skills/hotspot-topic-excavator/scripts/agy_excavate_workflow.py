# -*- coding: utf-8 -*-
"""
agy_excavate_workflow.py — Antigravity `run_workflow` 四路并行专题深挖编排器 (v3.5)
==================================================================================
适用环境：Google Antigravity `run_workflow` 原生多智能体编排工具。
设计目标：在单话题深挖中，将耗时最长的「多维联网检索 + 原文抓取 + 反方与跨界类比 + 中国镜像」
         拆分为 4 个独立上下文的 `flash` 子代理并发执行，按严格 JSON Schema 回收高纯度证据块，
         彻底消除单线程串行慢与长网页撑爆主上下文（Context Rot）两大痛点。

调用示例：
  run_workflow(
      ScriptPath="/Users/jiang/Desktop/qoder_workspace/hotspot/skills/hotspot-topic-excavator/scripts/agy_excavate_workflow.py",
      Description="四路并行深挖目标母题的一手账本、原话切片、钢人反方与中国镜像",
      Args={
          "topic": "代码生成廉价化后的软件验证债务危机 (Verification Debt)",
          "topology": "T2_rashomon",
          "seed_notes": "Nadella 访谈坦言验证成最难点 + 微软 M365 弱核测试漏网致德国酒店事故 + Claude Code 90% 自验证循环",
          "sources_dir": "/Users/jiang/Desktop/qoder_workspace/hotspot/reports/hotspot-topic-excavator_qoder/2026-11-18/ai-verification-debt/sources"
      }
  )
"""

import json

topic = args.get("topic", "")
topology = args.get("topology", "T1_event")
seed_notes = args.get("seed_notes", "")
sources_dir = args.get("sources_dir", "")

MINER_SCHEMA = {
    "type": "object",
    "properties": {
        "miner_track": {"type": "string"},
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "tier": {"type": "string", "description": "🔴 / 🟡 / 🟢"},
                    "source_priority": {"type": "string", "description": "P1 / P2 / P3"},
                    "category": {
                        "type": "string",
                        "description": "news_timeline | hard_fact | verbatim_quote | case_slice | mechanism_ledger | steelman_tension | china_mirror_toolchain",
                    },
                    "claim_or_fact": {"type": "string"},
                    "numbers_and_scope": {
                        "type": "string",
                        "description": "精确数字 + 统计口径/样本分母/时间窗口边界",
                    },
                    "verbatim_en_and_zh": {
                        "type": "string",
                        "description": "如有原话，提供英文原文 + 中文精译 + 时间戳/段落位置",
                    },
                    "surgical_case_slice_120": {
                        "type": "string",
                        "description": "如为案例，浓缩为 ≤120字【关键约束条件 + 反常结果落差】",
                    },
                    "source_title": {"type": "string"},
                    "source_url": {"type": "string"},
                    "published_date": {"type": "string"},
                },
                "required": ["tier", "source_priority", "category", "claim_or_fact", "source_url"],
            },
        },
        "evidence_gaps": {
            "type": "array",
            "items": {"type": "string"},
            "description": "检索后发现仍缺乏一手实证支撑的缺口（诚实列出，供下游避坑）",
        },
    },
    "required": ["miner_track", "findings", "evidence_gaps"],
}

save_hint = (
    f"若抓到关键 P1 原文或长视频逐字稿，可保存到 `{sources_dir}/` 下。"
    if sources_dir
    else ""
)

MINER_TASKS = [
    {
        "role": "P1 Fact & Mechanism Miner",
        "prompt": f"""<role>
你是「一手硬核事实、统计口径与底层机制挖掘员」。
</role>
<context>
目标主题：{topic}
母题拓扑：{topology}
已知种子线索：{seed_notes}
</context>
<motivation>
下游阿卷脚本严禁使用裸奔百分比或报新闻式空话，每组核心数据必须标明统计分母、样本限定与时间窗口，并拆清底层技术/商业成本传导机制。
</motivation>
<instructions>
1. 使用 `search_web` 与 `run_command`（可调用 `web_fetch.py` 或 `excavate_toolkit.py papers`）重点挖掘原论文、官方公告、财报、监管文件或权威研究报告。{save_hint}
2. 校验种子线索是否存在口径错配、子项大于总量、多日时间线压缩或同名机构不同报告混用。
3. 提取 5–8 条高含金量的 `hard_fact`、`news_timeline` 与 `mechanism_ledger`（输入约束 ➔ 传导机制 ➔ 二阶后果），诚实列出未查到的 `evidence_gaps`。
</instructions>""",
    },
    {
        "role": "Verbatim Quote & Case Slice Miner",
        "prompt": f"""<role>
你是「一手原话金句与 ≤120字手术案例切片挖掘员」。
</role>
<context>
目标主题：{topic}
已知种子线索：{seed_notes}
</context>
<motivation>
下游口播需要能够一锤定音的当事人/思想家英文原话金句（含精确中译与时间戳），以及压缩在 120 字以内的真实冲突案例切片（只留关键约束条件+反常结果落差）。
</motivation>
<instructions>
1. 使用 `search_web` 查找核心当事人、CEO、学者或思想家的未删节访谈、演讲与声明；若涉及 YouTube 视频或播客，可调用 `yt_transcript.py --digest` 或 `--podcast` 提取带 `[MM:SS]` 时间码的原话。{save_hint}
2. 提取 4–6 条一手权威引述（保留英文原文+中译）和 3–4 个真实案例故事（每个附带 `≤120字手术切片`）。
</instructions>""",
    },
    {
        "role": "Steelman Counter & Cross-Domain Miner",
        "prompt": f"""<role>
你是「钢人反方、信源独立性与跨领域类比发散挖掘员」（负责 30% 向外发散轴）。
</role>
<context>
目标主题：{topic}
母题拓扑：{topology}
已知种子线索：{seed_notes}
</context>
<motivation>
单向度顺着话题情绪引力写稿会沦为廉价焦虑贩卖或厂商软文；必须找到利益结构独立的第三方质疑（钢人反方）与跨行业历史类比（如印刷术、GPS海马体、Napster、航空安全冗余等），构建智识张力。
</motivation>
<instructions>
1. 使用 `search_web` 检索 HackerNews、Reddit、独立学者及竞争路线的最强合理反驳论据与方法学质疑，评估多信源之间是否真正利益独立。
2. 挖掘 1–2 条有实证支撑的跨领域/历史先例类比链。
3. 严守理论中立：只提供事实争议与历史先例，不引入哲学家流派标签。
</instructions>""",
    },
    {
        "role": "China Mirror & Solopreneur Toolchain Miner",
        "prompt": f"""<role>
你是「中国平行视角与超级个体工具链实操挖掘员」。
</role>
<context>
目标主题：{topic}
已知种子线索：{seed_notes}
</context>
<motivation>
面向中国超级个体与科技从业者，不能让受众只做海外新闻的旁观者；必须挖掘中国本土政策/大厂/开发者的平行路线（构成三角叙事），并将企业级高门槛建议翻译为个体日常工具（Claude Code / Cursor / Dify / Coze / n8n / OpenCode 等）的具体动作。
</motivation>
<instructions>
1. 使用 `search_web` 检索该议题在中国产业界、监管层、开源圈及本土创作者社区的平行进展与真实痛点表达。
2. 提炼 4–6 条中国平行事实/社区痛点，以及超级个体工具链级落地方案。
</instructions>""",
    },
]

phase("4-Track Parallel Deep Excavation")
log(f"Launching 4 specialized excavation miners for topic: {topic}")

miner_outputs = await parallel(
    MINER_TASKS,
    lambda task: agent(
        prompt=task["prompt"],
        schema=MINER_SCHEMA,
        role=task["role"],
        model="flash",
    ),
)

phase("Synthesize Evidence Bundle")
print(json.dumps({"topic": topic, "topology": topology, "tracks": miner_outputs}, ensure_ascii=False, indent=2))
