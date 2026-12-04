#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_report_template.py — 热点报告结构、时效宣誓与理论中立性合规审查器 (v3.0)
================================================================================
遵循 Anthropic Agent Skills 最佳实践「Give the Agent an Empirical Verification Gate」：
  1. 兼容位置参数与命名参数：
     - python3 verify_report_template.py
     - python3 verify_report_template.py reports/hotspot/report_daily_2026-11-17_pm.md
     - python3 verify_report_template.py --report <path> --mode daily
  2. 校验 9 大核心必选板块完整性（兼容 SOUL 经典标题与 v2.6/v3.0 标题变体）
  3. 校验 P0 / P1 数量配比、时间戳锚点、名人演讲/关键人物覆盖
  4. 校验「理论中立性纪律」：扫描是否存在未经授权的哲学家概念渗入（防框架污染）
  5. 校验 _week_clues.json 线索库 JSON 合法性与 report_daily.md 软链接健康度
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path


def get_project_root() -> Path:
    if "HOTSPOT_DIR" in os.environ and os.path.exists(os.environ["HOTSPOT_DIR"]):
        return Path(os.environ["HOTSPOT_DIR"]).resolve()
    cwd = Path.cwd().resolve()
    if (cwd / "reports" / "hotspot").exists() or (cwd / "config").exists():
        return cwd
    script_dir = Path(__file__).resolve().parent
    for cand in [script_dir.parent, script_dir.parent.parent, script_dir.parent.parent.parent]:
        if (cand / "reports" / "hotspot").exists() or (cand / "config").exists():
            return cand
    return cwd


PROJECT_ROOT = get_project_root()
REPORTS_DIR = PROJECT_ROOT / "reports" / "hotspot"


def resolve_target_report(report_arg: str = None, mode: str = "daily") -> Path:
    if report_arg:
        p = Path(report_arg)
        return p if p.is_absolute() else (PROJECT_ROOT / p).resolve()
    link_name = "report_daily.md" if mode == "daily" else "report_weekly.md"
    softlink = REPORTS_DIR / link_name
    if softlink.exists():
        return softlink.resolve()
    pattern = "report_daily_*.md" if mode == "daily" else "report_weekly_*.md"
    candidates = [c for c in REPORTS_DIR.glob(pattern) if not c.name.startswith("_")]
    if candidates:
        candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return candidates[0]
    return softlink


def main() -> int:
    parser = argparse.ArgumentParser(description="热点策略报告多维合规验证门控 (v3.0)")
    parser.add_argument("positional_report", nargs="?", default=None, help="待检报告路径（可选）")
    parser.add_argument("--report", default=None, help="待检报告路径（兼容 --report 参数）")
    parser.add_argument("--mode", default="daily", choices=["daily", "weekly"], help="daily 或 weekly")
    parser.add_argument("--strict-v3", action="store_true", help="强制要求独立或子节包含 🎤 名人演讲雷达标识")
    args = parser.parse_args()

    target_str = args.report or args.positional_report
    report_path = resolve_target_report(target_str, args.mode)
    softlink = REPORTS_DIR / ("report_daily.md" if args.mode == "daily" else "report_weekly.md")
    clues_file = REPORTS_DIR / "_week_clues.json"

    checks = []
    warnings_list = []
    failures = []

    def check(name: str, ok: bool, detail: str = ""):
        status = "PASS" if ok else "FAIL"
        checks.append((status, name, detail))
        if not ok:
            failures.append(name)

    def warn(name: str, detail: str = ""):
        checks.append(("WARN", name, detail))
        warnings_list.append(name)

    exists = report_path.exists()
    check("文件存在性", exists, str(report_path))
    if not exists:
        print(f"[FAIL] 未找到待测报告文件: {report_path}")
        return 1

    size = report_path.stat().st_size
    text = report_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    check("文件体积达标 (>2KB)", size > 2048, f"{size:,} bytes")
    check("文件行数达标 (>40 行)", len(lines) > 40, f"{len(lines)} 行")

    is_engine_raw = ("全景热点采集原始底表" in text) or ("## 🌟 S 级核心信号" in text and "## 📋 本期热点清单" not in text)

    if is_engine_raw:
        print(f"[INFO] 识别报告类型：采集引擎原始底表 (Engine Harvest Draft) -> {report_path.name}")
        check("包含 S 级核心快讯板块", "## 🌟 S 级核心信号" in text)
        check("包含 7d 名人演讲与思想雷达板块", "## 🎤 名人关键演讲" in text or "名人演讲" in text)
        check("包含平台热点总览板块", "## 📊 平台热点总览" in text)
    else:
        print(f"[INFO] 识别报告类型：深度内容策略终稿 (SOUL v3.0 Strategy Report) -> {report_path.name}")
        # 9 大核心必选模块（兼容历史与 v3.0 标题）
        mandatory_9 = [
            (r"^##\s+📋\s*本期热点清单", "1/9 📋 本期热点清单"),
            (r"^##\s+🇨🇳\s*(今日|本周)中国\s*AI\s*圈", "2/9 🇨🇳 中国 AI 圈动态"),
            (r"^##\s+(👤|🎤).*(关键人物|名人.*演讲)", "3/9 👤/🎤 关键人物观点与名人演讲追踪"),
            (r"^##\s+🔍\s*深度分析", "4/9 🔍 深度分析"),
            (r"^##\s+💡\s*选题建议", "5/9 💡 选题建议"),
            (r"^##\s+(💔|📢)\s*受众痛点", "6/9 💔/📢 受众痛点洞察库"),
            (r"^##\s+(⚙️|📊)\s*(执行路径|采集执行)报告", "7/9 ⚙️/📊 采集执行与透明度报告"),
            (r"^##\s+(📡|🗓️)\s*(本周线索|周内信号连续性追踪)", "8/9 📡/🗓️ 周内线索连续性追踪"),
            (r"^##\s+(💡\s*素材深挖提示|💎\s*深挖候选清单)", "9/9 💎 素材深挖交接候选清单"),
        ]
        if args.mode == "weekly":
            # 周报最后一项允许为跨周总结或深挖候选
            mandatory_9[-1] = (r"^##\s+(💡|💎|📈|🔭)", "9/9 周报收束/深挖建议章节")

        passed_sections = 0
        for pattern, label in mandatory_9:
            ok = bool(re.search(pattern, text, re.M))
            if ok:
                passed_sections += 1
            check(f"必选章节 {label}", ok)

        # P0 / P1 条目统计
        p0_count = len(re.findall(r"^\|\s*\*\*P0\*\*\s*\|", text, re.M)) + len(re.findall(r"^\|\s*P0\s*\|", text, re.M))
        p1_count = len(re.findall(r"^\|\s*\*\*P1\*\*\s*\|", text, re.M)) + len(re.findall(r"^\|\s*P1\s*\|", text, re.M))
        check("包含 P0 核心热点 (≥3 条)", p0_count >= 3, f"P0={p0_count} 条")
        if args.mode == "daily":
            if p1_count >= 4 or "本期信号不足" in text:
                check("P1 热点数量合规 (≥4 条或已声明原因)", True, f"P1={p1_count} 条")
            else:
                check("P1 热点数量合规 (≥4 条或已声明原因)", False, f"仅 {p1_count} 条且未声明信号不足原因")

        # 时效时间戳锚点校验
        ts_hits = len(re.findall(r"(202\d-\d{2}-\d{2}|\b\d{1,2}/\d{1,2}\s+\d{2}:\d{2}|CST|7d演讲雷达)", text))
        check("明确时间戳锚点充足 (≥8 处)", ts_hits >= 8, f"检测到 {ts_hits} 处时间锚点")

        # 名人演讲/思想雷达覆盖提示
        has_speech_block = bool(re.search(r"(🎤|演讲|访谈|对谈|播客|Substack|Harari|赫拉利|Dalio|达利欧|达里奥)", text, re.I))
        if args.strict_v3:
            check("覆盖 🎤 名人演讲/深度长对谈雷达信号", has_speech_block)
        elif not has_speech_block:
            warn("未检测到显式演讲/长对谈信号标识", "建议核查 speech_radar.py 是否有 7d 新演讲遗漏")
        else:
            check("覆盖名人观点/演讲/深度对谈信号", True)

        # 引用演讲逐字稿三件套完整性校验（原文 .md + 中文精译 _zh.md + 深度还原 _restore.md）
        speeches_dir = REPORTS_DIR / "speeches"
        ref_stems = sorted(set(re.findall(r"speeches/(\d{4}-\d{2}-\d{2}_[A-Za-z0-9_-]{11})\.md", text)))
        existing_refs = [st for st in ref_stems if (speeches_dir / f"{st}.md").exists()]
        if existing_refs:
            trio_gaps = []
            for st in existing_refs:
                raw_p = speeches_dir / f"{st}.md"
                raw_head = raw_p.read_text(encoding="utf-8", errors="replace")[:1500]
                lang_m = re.search(r"\*\*字幕语言\*\*[：:]\s*`([^`]+)`", raw_head)
                lang = lang_m.group(1).strip().lower() if lang_m else "en"
                if not lang.startswith("zh"):
                    zh_p = speeches_dir / f"{st}_zh.md"
                    if not zh_p.exists() or zh_p.stat().st_size <= 2048:
                        trio_gaps.append(f"{st}_zh.md")
                res_p = speeches_dir / f"{st}_restore.md"
                if (
                    not res_p.exists()
                    or res_p.stat().st_size <= 4000
                    or "restore_mode:" not in res_p.read_text(encoding="utf-8", errors="replace")[:800]
                ):
                    trio_gaps.append(f"{st}_restore.md")
            if not trio_gaps:
                check("引用演讲三件套完整性（原文/_zh/_restore）", True, f"{len(existing_refs)}/{len(existing_refs)} 齐备")
            elif args.strict_v3:
                check(
                    "引用演讲三件套完整性（原文/_zh/_restore）",
                    False,
                    f"缺失三件套组件: {', '.join(trio_gaps)}（请运行 agy_speech_translate_restore.py 并完成 /video-deep-restore）",
                )
            else:
                warn(
                    "引用演讲三件套尚有缺口",
                    f"缺失: {', '.join(trio_gaps)}（建议补齐中文精译与深度还原精炼版）",
                )

        # 理论中立性纪律检查（禁止在采集报告中擅自套用哲学家流派标签）
        forbidden_theory_terms = [
            "赵汀阳", "动词哲学", "布尔迪厄", "Bourdieu", "福柯", "Foucault",
            "海德格尔", "Heidegger", "韩炳哲", "拉康", "Lacan", "van Gennep", "通过仪式",
        ]
        leaked = [t for t in forbidden_theory_terms if t in text]
        check(
            "理论中立性门控（零预设哲学家概念污染）",
            len(leaked) == 0,
            "净空通过" if not leaked else f"发现疑似理论渗入词: {leaked}",
        )

    # 线索持久化文件校验
    if clues_file.exists():
        try:
            clues_obj = json.loads(clues_file.read_text(encoding="utf-8"))
            check("_week_clues.json 格式合法", isinstance(clues_obj, dict), f"共 {len(clues_obj)} 条历史/活跃线索")
        except Exception as e:
            check("_week_clues.json 格式合法", False, str(e))

    # 软链接健康度
    if softlink.is_symlink() or softlink.exists():
        check(f"最新软链接 {softlink.name} 有效", True, f"-> {softlink.resolve().name}")
    else:
        warn(f"软链接 {softlink.name} 尚未创建", "交付前请执行 ln -sf 更新软链接")

    print("=" * 68)
    print(f"REPORT COMPLIANCE AUDIT v3.0 -- {report_path.name}")
    print("=" * 68)
    for status, name, detail in checks:
        suffix = f" ({detail})" if detail else ""
        print(f"  [{status:4s}] {name}{suffix}")
    print("=" * 68)
    print(f"审查汇总: {sum(1 for s, _, _ in checks if s == 'PASS')} PASS | {len(warnings_list)} WARN | {len(failures)} FAIL")
    if failures:
        print(f"[FAIL] 未通过门控项: {failures}")
        return 1
    print("ALL CHECKS PASSED -- 报告结构、时效锚点与理论中立性校验 100% 通过！")
    return 0


if __name__ == "__main__":
    sys.exit(main())
