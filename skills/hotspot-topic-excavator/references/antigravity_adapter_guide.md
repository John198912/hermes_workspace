# Antigravity 环境与历史案例库适配指南 (Adapter Guide v3.5)

> **用途**：`references/` 目录下保留了 20+ 份在实战中沉淀的高价值挖掘方法论与校准案例（如罗生门模式、GPS 类比链、B 端中国视角 8 维矩阵、国际治理中文补强等）。由于部分早期文档编写于 Hermes / Qoder 时期，阅读那些历史文档时请自动按本表映射为 **Antigravity v3.5 原生动作**：

| 历史文档中的旧工具/旧概念 | Antigravity v3.5 原生等效方案 |
|--------------------------|------------------------------|
| `mcp__brave_search__*` / `Tavily` / `WebSearch` | 调用原生 **`search_web`** 工具（支持 `domain` 参数定向检索如 `arxiv.org`、`reddit.com`、`gov.cn`） |
| `brave_llm_context` / `WebFetch` / `read_url_content` | 调用 `run_command` 运行 **`python3 skills/hotspot-topic-excavator/scripts/web_fetch.py <url> --save <topic_dir>/sources/xxx.md`**（内置 Jina ➔ 直连 DOM 双级自动级联） |
| `~/.hermes/skills/byted-web-search/...`（豆包搜索） | 直接使用原生 **`search_web`** 执行对应的中文关键词组合检索（保留原文档经典的「8 维中国视角检索词矩阵」思想，无需调用失效的旧脚本路径） |
| 多路串行搜索耗时过长 | 调用原生 **`run_workflow`** 运行 [agy_excavate_workflow.py](file:///Users/jiang/Desktop/qoder_workspace/hotspot/skills/hotspot-topic-excavator/scripts/agy_excavate_workflow.py)，一键并发启动 4 个 `flash` 挖掘子代理 |
| Apple Podcasts `extra_snippets` 碰运气提取章节 | 直接运行 **`python3 skills/hotspot-topic-excavator/scripts/yt_transcript.py --podcast "<播客名或ID>"`** 免鉴权直取完整时间码与 Show Notes |
| 学术论文与顶刊文献核验 | 运行 **`python3 skills/hotspot-topic-excavator/scripts/excavate_toolkit.py papers "<query>"`** 并发直查 OpenAlex + arXiv |
| 旧版 `Layer 2（RIVET 大纲）` & `Layer 3（6 选题）` | 已按 v3.0+ 架构解耦原则替换为 **「⚙️ 第 5 类：底层机制与单位经济账拆解」+「🤝 下游无缝交接卡（全 16 结构选型码 + Q0→Q3 追问种子 + 证据缺口清单）」** |
