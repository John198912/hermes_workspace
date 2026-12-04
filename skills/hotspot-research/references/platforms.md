# 全景信息源矩阵与平台评级 (Platforms) — v3.0 双时钟架构版

> **加载时机**：执行 `Step 1` 多源扩展采集或排查受限源替代路径时读取。
> **配置单一事实源**：机器可读端点统一维护在 [config/sources_registry.json](file:///Users/jiang/Desktop/qoder_workspace/hotspot/config/sources_registry.json)，新增频道或 RSS 仅需修改该 JSON，无需改动引擎代码。

---

## 一、双时钟信号分层架构

| 时钟轨道 | 窗口长度 | 覆盖内容形态 | 核验规则 |
|---------|---------|-------------|---------|
| **Clock A：24h 快讯脉冲轨** (`24h_pulse`) | 严格 24h（>48h 降级 P2 标 `⚠️回溯`，>72h 剔除） | 模型/API发布、大厂财报、并购交割、安全漏洞、GitHub 飙升仓库、HN 热帖、国内热搜 | 必须具备分钟级或当日明确时间戳（折算 CST） |
| **Clock B：7d 名人演讲与思想雷达轨** (`7d_speech_radar`) | 日报 7d / 周报 14d（配合 `fingerprints_speeches.json` 防重复） | 名人关键演讲（赫拉利/达利欧等）、巅峰长访谈（1–4h）、Substack 深度长文、橡树备忘录、中文商业长播客 | 必须标注 `[首发 YYYY-MM-DD · 7d演讲雷达]`，若含视频须用 `speech_radar.py extract` 提取带时间戳原话 |

---

## 二、全球名人演讲与顶级长对谈视频源（YouTube Atom 免 Key 直连）

通过 `https://www.youtube.com/feeds/videos.xml?channel_id={ID}` 毫秒级获取精确 ISO 发布时间与描述，由 `speech_radar.py` 自动并发轮询：

| 频道名称 | Channel ID | 评级 | 信号定位 |
|---------|-----------|------|---------|
| **Yuval Noah Harari Official** | `UC2m77KGMIKZCD0Kw35-4shQ` | S | 赫拉利官方演讲、制度信任与 AI Agent 文明冲击 |
| **Principles by Ray Dalio** | `UCqvaXJ1K3HheTPNjH-KpwXQ` | S | 达利欧债务大周期、市场泡沫与人生/组织原则 |
| **Dwarkesh Patel Podcast** | `UCXl4i9dYBrFOabk0xGmbkRA` | S | 硅谷最硬核长访谈（Amodei / Chollet / 顶尖学者 2–3h 深挖） |
| **Lex Fridman Podcast** | `UCSHZKyawb77ixDdsGog4iWA` | S | 全球科技、地缘与历史思想家超长深度对话 |
| **World Economic Forum (Davos)** | `UCw-kH-Od73XDAt7qtH9uBYA` | S | 达沃斯论坛各国元首、IMF/央行与科技领袖关键演讲 |
| **Stanford HAI** | `UChugFTK0KyrES9terTid8vA` | S | 斯坦福以人为本 AI 研究院学术与治理峰会讲坛 |
| **Andrej Karpathy** | `UCXUPKJO5MZQN11PqgIvyuvQ` | S | 大模型底层原理与实用工作流标杆教学 |
| **TED Talks** | `UCAuUUnT6oDeKwE6v1NGQxug` | A | 高概念跨学科演讲（重点命中 VIP 讲者过滤） |
| **No Priors / Latent Space** | `UCSI7h9hydQ40K5MJHnCrQvw` / `UCvi5jNRoRVm436TVAXet1kQ` | A | AI 创始人与一线 Agent 架构师深度播客 |
| **All-In / Acquired / a16z / YC** | `UCESLZhusAkFfsNsApnjF_Cg` / `UCyFqFYfTW2VoIQKylJ04Rtw` 等 | A | 硅谷一级市场资本风向、算力账本与商业史深剖 |
| **Dan Koe Talks** | `UCWXYDYv5STLk-zoxMP2I1Lw` | A | 超级个体与一人企业数字产品系统代表频道 |

---

## 三、思想家 Substack / 独立专栏与中文旗舰播客

### 3.1 结构化 RSS / Atom 源（含精确 `pubDate`）
- **Ray Dalio (`raydalio.substack.com/feed`)** [S]：桥水达利欧 *Principled Perspectives* 一手宏观与政经长文
- **The Pragmatic Engineer (`newsletter.pragmaticengineer.com/feed`)** [S]：软件工程组织剧变与科技巨头 CEO 独家专访
- **Ethan Mollick (`oneusefulthing.org/feed`)** [S]：AI 赋能个体工作与教育的实证基准
- **Import AI (`importai.substack.com/feed`)** [S]：Jack Clark 主笔，前沿对齐与产业暗线
- **SemiAnalysis (`newsletter.semianalysis.com/feed`)** [S]：半导体产能、云厂 CapEx 与算力金融链穿透
- **Exponential View / Noahpinion / Interconnects / Benedict Evans / Simon Willison / Latent Space** [A-S]

### 3.2 中文旗舰深度播客（Apple Podcasts Lookup API 免鉴权直连）
- **张小珺Jùn｜商业访谈录** (`1634356920`) [S]：国内大模型与硬科技核心人物长篇深度访谈
- **十字路口Crossing** (`1729552193`) [S]：AI 时代产品创新与新一代超级个体叙事
- **硅谷101** (`1498541229`) [S]：硅谷资本、基础设施与商业模式一手拆解
- **Radio Davos** (`1504682164`) [A]：世界经济论坛官方深度音频专访

### 3.3 Jina Reader 官网专栏巡检
- `anthropic.com/research` · `darioamodei.com` · `ynharari.com` · `oaktreecapital.com/insights` (Howard Marks) · `blog.samaltman.com` · `karpathy.bearblog.dev/blog/`

---

## 四、快讯聚合、开源工程与国内社交脉冲源

| 信息源 | 评级 | 采集方式 | 价值与注意事项 |
|-------|------|---------|--------------|
| **AI HOT v1 (`aihot.news/api/v1/items`)** | S | `hotspot_engine.py` 直连 (`selected` + 高分 `all`) | 中外 AI 24h 核心雷达；严禁回退已废弃的 `virxact.com` 旧域名 |
| **HackerNews Firebase API** | A | 并发拉取 Top 25 含秒级 Unix 时间戳 | 全球极客真实态度试金石（高分热帖必看评论区争议） |
| **GitHub Search API (AI/Agent)** | A | 近 14 天创建/48h 活跃高星仓检索 | 捕捉 `open-code-review`、`Coral`、`SkillEvaluator` 等可落地个体装备 |
| **B站（科技区 rid=36 + 全站热门）** | A | 官方开放 JSON 接口 | 国内中长视频选题风向标 |
| **微博热搜 / 百度热搜 / 搜狗微信** | A-B | 带 Referer API / HTML 提取 | 捕捉国内大众情绪触发点（如免费大模型限额、虚拟人合规罚单、职场裁员） |
| **Reddit / X / 小红书 / 抖音** | 受限补采 | `search_web(domain=...)` 或委托 `browser` 子代理 | Reddit API 遇 403 时优先用 `search_web`；仅当用户明确要求交互浏览页面时调用 `invoke_subagent(TypeName="browser", Model="flash")` |
