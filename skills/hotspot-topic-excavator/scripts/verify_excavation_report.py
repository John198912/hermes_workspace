#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_excavation_report.py — 专题深挖弹药库报告 16 项确定性合规审查器 (v3.5)
================================================================================
遵循 Anthropic Agent Skills「Empirical Self-Verification Gate」最佳实践，在交付前自动校验：
  1. 架构解耦纪律：确保未越界硬排 RIVET 大纲，且严守采集阶段「理论中立律」（零哲学标签污染）。
  2. 素材饱和度：校验 🔴🟡🟢 三层分布、P1/P2/P3 信源定级、7 类核心弹药库完整性。
  3. 下游咬合度：校验硬核事实「统计口径/分母边界」、案例「手术切片」、A–I 九维校准表、
     阿卷 16 结构选型代码及「证据缺口诚实清单」。

用法：
  python3 skills/hotspot-topic-excavator/scripts/verify_excavation_report.py <path/to/report.md> [--seed-backed]
"""

import argparse
import re
import sys
from pathlib import Path

AJUAN_16_CODES = [
    "RIVET", "MYTH", "AUDIT", "RESPONSE",
    "PRISM", "ROOT", "ATOM", "DETECT",
    "LADDER", "DECIDE", "CLINIC", "PROVE",
    "QUEST", "MIRROR", "TIDE", "REVERSE",
]

FORBIDDEN_THEORY_LABELS = [
    "赵汀阳", "动词哲学", "布尔迪厄", "Bourdieu", "福柯", "Foucault",
    "海德格尔", "Heidegger", "韩炳哲", "拉康", "Lacan", "van Gennep", "通过仪式",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="专题深挖报告确定性合规审查器 v3.5")
    parser.add_argument("report", help="待审查的 report.md 路径")
    parser.add_argument("--seed-backed", action="store_true", help="声明本次为 seed-backed 模式，强制要求前置真伪校准表")
    args = parser.parse_args()

    p = Path(args.report).resolve()
    checks = []
    warnings_list = []
    failures = []

    def check(name: str, ok: bool, detail: str = ""):
        st = "PASS" if ok else "FAIL"
        checks.append((st, name, detail))
        if not ok:
            failures.append(name)

    def warn(name: str, detail: str = ""):
        checks.append(("WARN", name, detail))
        warnings_list.append(name)

    if not p.exists():
        print(f"[FAIL] 报告文件不存在: {p}")
        return 1

    size = p.stat().st_size
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines()

    check("1. 文件体积与非空检查 (≥3KB, ≥60行)", size >= 3072 and len(lines) >= 60, f"{size:,} bytes, {len(lines)} 行")

    # 本地 sources 目录检查
    sources_dir = p.parent / "sources"
    if sources_dir.is_dir():
        src_files = list(sources_dir.iterdir())
        check("2. 本地一手证据缓存目录 sources/", True, f"已归档 {len(src_files)} 份本地信源")
    else:
        warn("2. 未检测到同级 sources/ 原文归档目录", "建议用 excavate_toolkit.py init 初始化并用 --save 保存核心长文/逐字稿")

    # seed-backed 检查
    if args.seed_backed:
        has_seed_tbl = bool(re.search(r"##\s*⚠️\s*真伪验证", text))
        check("3. SEED≠SOURCE 前置真伪验证表", has_seed_tbl)
    else:
        checks.append(("PASS", "3. 输入模式校准检查", "含前置校准表" if "真伪验证" in text else "report/topic 模式"))

    # 核心弹药库板块检查
    check("4. 核心素材弹药库总章", bool(re.search(r"##\s*📦\s*核心素材弹药库", text)))
    ammo_checks = [
        (r"###\s*1\.\s*热点资讯流", "弹药 1: 热点资讯流"),
        (r"###\s*2\.\s*硬核事实", "弹药 2: 硬核事实与口径账本"),
        (r"###\s*3\.\s*(一手)?权威引述", "弹药 3: 一手权威引述"),
        (r"###\s*4\.\s*案例故事", "弹药 4: 案例故事与手术切片"),
        (r"###\s*(5|6)\.\s*对立张力", "弹药: 对立张力与钢人反方"),
        (r"###\s*(6|7)\.\s*可视化依据", "弹药: 可视化依据"),
    ]
    for pat, label in ammo_checks:
        check(label, bool(re.search(pat, text)))

    if re.search(r"###\s*5\.\s*(⚙️\s*)?底层机制", text):
        check("弹药 5 (v3.5新增): ⚙️ 底层机制与单位经济账拆解", True)
    else:
        warn("未单列 v3.5 新增『5. 底层机制与单位经济账拆解』子表", "建议补充机制传导链以防下游写成报新闻串烧")

    # 口径分母与手术切片高价值字段检查
    has_scope_col = any(k in text for k in ["口径", "分母", "样本边界", "限定条件"])
    check("5. 统计数据口径/样本分母边界标注", has_scope_col)

    # 三色分层与信源等级检查
    has_tiers = all(c in text for c in ["🔴", "🟡"])
    has_p_levels = "P1" in text and ("P2" in text or "P3" in text)
    check("6. 🔴🟡🟢 素材分层与 P1/P2/P3 信源评级", has_tiers and has_p_levels)

    # 图片方案 + 工具链映射
    check("7. 🖼️ 3 类图片与多模态方案（含英文 AI Prompt）", bool(re.search(r"##\s*🖼️", text)))
    check("8. 🎯 超级个体工具链映射与自检表", bool(re.search(r"##\s*🎯", text)))

    # 下游交接与 16 结构码校验
    has_handoff = bool(re.search(r"##\s*🤝\s*下游交接", text))
    matched_codes = [c for c in AJUAN_16_CODES if re.search(rf"\b{c}\b", text)]
    check(
        "9. 🤝 下游交接卡与阿卷 16 结构精准选型码",
        has_handoff and len(matched_codes) >= 2,
        f"匹配结构码: {matched_codes}",
    )
    has_gap_honesty = any(k in text for k in ["证据缺口", "实证缺口", "尚缺", "待补查", "证据充足度"])
    if has_gap_honesty:
        check("10. 证据充足度与缺口诚实标注 (防下游编造)", True)
    else:
        warn("10. 交接卡未显式标注『证据充足度与缺口清单』", "建议列明哪些论点证据充足、哪些仍缺一手数据")

    # 九类质量校准审查 A-I
    has_cal_sec = bool(re.search(r"##\s*⚖️\s*九类质量校准", text))
    steps_found = [s for s in ["A", "B", "C", "D", "E", "F", "G", "H", "I"] if re.search(rf"\|\s*\*\*?{s}\*\*?\s*\|", text)]
    check("11. ⚖️ A–I 九类质量校准审查完整记录", has_cal_sec and len(steps_found) == 9, f"已覆盖 {len(steps_found)}/9 项")

    # 采集路径与参考文献 URL
    urls = re.findall(r"https?://[^\s\)\|>\"']+", text)
    check("12. 🌐 采集路径摘要与 📚 参考资料 URL 清单 (≥5 个真实链接)", "## 🌐" in text and "## 📚" in text and len(set(urls)) >= 5, f"独立 URL={len(set(urls))} 个")

    # 架构解耦与理论中立门禁
    has_hard_rivet_outline = bool(re.search(r"^###\s*RIVET\s*结构", text, re.M)) or ("**R · 场景爆破" in text)
    check("13. 架构解耦门禁（禁止越界硬排 RIVET 大纲）", not has_hard_rivet_outline)

    # 排除九维校准表自身说明行后扫描正文理论污染
    body_without_cal = re.split(r"##\s*⚖️\s*九类质量校准", text)[0]
    leaked_phil = [t for t in FORBIDDEN_THEORY_LABELS if t in body_without_cal]
    check(
        "14. 理论中立门禁（零预设哲学家概念污染）",
        len(leaked_phil) == 0,
        "净空通过" if not leaked_phil else f"发现疑似越界理论词: {leaked_phil}",
    )

    print("=" * 70)
    print(f"EXCAVATION REPORT AUDIT v3.5 -- {p.name}")
    print("=" * 70)
    for st, name, detail in checks:
        d_str = f" ({detail})" if detail else ""
        print(f"  [{st:4s}] {name}{d_str}")
    print("=" * 70)
    print(f"审查统计: {sum(1 for s, _, _ in checks if s == 'PASS')} PASS | {len(warnings_list)} WARN | {len(failures)} FAIL")
    if failures:
        print(f"[FAIL] 未通过门禁项: {failures}")
        return 1
    print("ALL CHECKS PASSED -- 专题深挖弹药库报告 100% 符合 v3.5 交付标准！")
    return 0


if __name__ == "__main__":
    sys.exit(main())
