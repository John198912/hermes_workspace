# 名人关键演讲与深度长对谈采集作战手册 (Speech Collection Playbook)

> **加载时机**：当 `speech_radar.py scan` 发现 VIP 思想家新发声，或用户点名追踪某位思想家/企业家（如尤瓦尔·赫拉利、瑞·达利欧、霍华德·马克斯、Dario Amodei 等）最新演讲时按需加载。

---

## 一、为什么要把「名人演讲」从 24h 快讯中解耦？（The Architectural Why）

1. **发布频次与发酵周期不对称**：API 降价每天发生，但赫拉利在达沃斯/大学讲坛的年度演讲、达利欧关于债务与 AI 泡沫的深度专访往往数周才出一次，且中英文字幕/媒体实录常滞后 24–96 小时。若套用死板的「超 48h 降级、超 72h 丢弃」，90% 的顶级思想弹药会被静默误杀。
2. **下游阿卷长视频的「脊梁刚需」**：`ajuan-script-architect` 要求拒绝「报新闻串烧」，必须建立纵向递进的问题锁链与跨学科概念手术刀。名人深度演讲恰恰提供**高压缩比的核心隐喻、历史周期参照系与制度级追问**，而当日 24h 快讯提供**热腾腾的现实数据切口**——两者碰撞才能产出旗舰级母稿。

---

## 二、高效五步打捞与三件套沉淀法（防上下文腐化 Anti-Context-Rot）

### Step 1：并发雷达扫描（3–5 秒锁定近 7 天未采信号）
```bash
python3 skills/hotspot-research/scripts/speech_radar.py scan --days 7
```
- 查看输出中带 `[🆕]` 与 `🎯VIP` 标记的条目（自动读取 `config/sources_registry.json` 中的 15 个 YouTube 讲坛频道、11 个 Substack/RSS 与 4 个旗舰播客）。
- 周报模式将 `--days 7` 调为 `--days 14`。

### Step 2：闭门峰会与非视频渠道补盲（`search_web`）
部分重磅发声（如达沃斯闭门圆桌、格林威治经济论坛、投行电话会、主流外媒专访）不一定第一时间上传个人 YouTube 频道。执行 1–2 组精准检索：
- 调用 `search_web(query='"Yuval Noah Harari" OR "Ray Dalio" speech OR interview 2026')`
- 若检索到文字实录网页，可尝试 `curl -sL --max-time 15 "https://r.jina.ai/<URL>" | head -n 180` 提取正文；若遇 `r.jina.ai` 401/超时，立刻降级为直连 RSS/Atom 或 Python 直抓 HTML 与 `search_web` 交叉提取。

### Step 3：长视频逐字稿「高密时间窗切片」（严禁裸读数万词生字幕）
对选定的高价值 YouTube 演讲视频（建议时长 ≥ 10 分钟，跳过纯宣传 Short），运行：
```bash
python3 skills/hotspot-research/scripts/speech_radar.py extract <video_id_or_url> --top 8
```
- **工作原理**：脚本自动调用 `.venv` 中的 `youtube-transcript-api`，将数千行碎字幕聚合成 90 秒语义块，按「反常识转折词 + 量化账本密度」打分，将完整原文档案存入 `reports/hotspot/speeches/{YYYY-MM-DD}_{video_id}.md`，而向终端仅打印 **Top 8 高分原话时间窗** 及三件套目标路径。
- **精读上下文**：若某个时间窗（如 `[38:05-39:36]`）极具爆发力，再使用 Antigravity 原生 `read_file` 工具定向读取对应文件前后 2 段，确保引述不脱离语境。

### Step 4：逐字稿全量中文精译与 `/video-deep-restore` 内容精炼版沉淀（强制闭环）
在每篇外文逐字稿落盘后，必须同目录补齐**完整中文精译版（`{date}_{video_id}_zh.md`）**与**深度还原内容精炼版（`{date}_{video_id}_restore.md`）**，形成「原文 `.md` + 中文精译 `_zh.md` + 深度还原 `_restore.md`」三件套标准资产：
- **豁免规则**：若原视频字幕语言为中文（`zh*`），跳过 `_zh.md`，仅生成 `_restore.md`。
- **推荐标准两段式执行流**（防上下文腐化 + 规避工作流内计划钩子阻塞）：
  1. **Phase 1（Workflow 并行精译与全片 Map 提纯）**：调用 `run_workflow` 运行 `skills/hotspot-research/scripts/agy_speech_translate_restore.py`（默认 `phase_mode="map_only"`、`skip_existing=True`），使用 `flash` 子代理按 ~1,500–1,800 词切片并发完成 100% 全量中文精译（保留全部 `[MM:SS-MM:SS]` 与 Top 高光窗、清理口癖与 ASR 错词、术语首现附英文），确定性写入 `{date}_{video_id}_zh.md` 并持久化全片结构化底稿至 `reports/hotspot/speeches/.extract_cache/{stem}_extract.json`。
  2. **Phase 2（主代理完成 `/video-deep-restore` full 深度还原与门禁清零）**：读取 `_extract.json`（及按需 `read_file` 精查 `_zh.md`/原 `.md`），主动调用 `search_web` 核验 2–4 条最高风险数据/论文/书目断言，严格按 `video-deep-restore` V3.0 8 大正交模块落盘 `{date}_{video_id}_restore.md`（包含 Mermaid `flowchart`、`[原片]`/`[AI推演]`/`[外部核实]` 三标隔离、钢人反方与 5 维锚定评分）。
  3. **确定性验收与清理**：逐篇运行下方门禁确保 `FAIL=0`（并清零可消除 `WARN`），全部通过后清理 `.extract_cache/` 并跑 `status` 盘点：
     ```bash
     python3 ~/.gemini/config/skills/video-deep-restore/scripts/verify_restore_note.py reports/hotspot/speeches/{stem}_restore.md --mode full
     python3 skills/hotspot-research/scripts/speech_radar.py status
     ```

### Step 5：「宏观演讲 × 当日快讯」跨轨缝合（阿卷专属弹药配方）
提炼演讲素材进入报告时，必须完成**四个必填锚点**与**三件套互链挂出**：
1. **场合与精确首发时间**：标注 `[首发 YYYY-MM-DD · 演讲/长对谈雷达]` 及具体活动/播客名称（严禁把几年前的旧演讲包装成近期发声），并附 `[原始视频]` · `[原文逐字稿]` · `[中文精译]` · `[深度还原精炼版]`  clickable 链接。
2. **核心反常识论断**：一句话剥离寒暄，直指讲者最锋利的结构性判断。
3. **一手双语原话 + 时间戳**：保留英文原句 + 准确有力的中文译文 + `[MM:SS]` 定位，供写稿直接引用。
4. **当日快讯对撞钩子（Cross-Track Pairing）**：指出这场演讲能解释或刺破今天 `24h_pulse` 中的哪条具体新闻！（例如：用达利欧对债务驱动型技术泡沫的判词，刺破当日云厂/芯片厂循环融资的新闻账本；用赫拉利对「官僚信任外包给 AI」的警告，对撞当日企业级软件故障或 Agent 越权案例。）
