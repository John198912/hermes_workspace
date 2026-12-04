# 主权AI与智能体组织的“阿尔法保卫战”（V2.0 融合校准版）：闭源依赖下的知识虹吸、结构性稀释与反消融架构

- **研究截止日期**：2026年11月14日
- **核心命题**：Palantir CEO Alex Karp 的“主权AI（Sovereign AI）”战略实质，以及智能体组织（Agentic Organizations）在使用闭源前沿模型时，其内部创新“阿尔法（Alpha）”被吸收、稀释或因垂直竞争而消融的多维传导机制与破局架构
- **方法论与证据标准**：采用**四级证据分级**（① Karp 具名原话与官方公告 $\to$ ② Palantir 无署名商业白皮书 $\to$ ③ 独立学术实证、厂商条款与监管文本 $\to$ ④ 司法与行政执法案例），坚持“激励结构警告 $\neq$ 已证实大规模违约吸收”，严格校准时间线、技术条件边界与商业利益相关性。

> [!IMPORTANT]
> **核心判断（Executive Thesis）**：经过技术机制、合同条款、经济学文献与司法案例的交叉核验，**“闭源 AI 吸收智能体组织阿尔法并导致其消融”这一命题部分成立，但真实传导路径比“你输入一句话，闭源模型明天就学会”的直觉复杂得多**。在主流企业级 API 默认不训练（`training=False`）的契约前提下，**“直接文本入权重”并非当下最普遍的失血口；真正的阿尔法消融同时经由两条隐蔽轨道发生**：
> 1. **直接与半直接泄露轨道**：并非主要走模型权重，而是走更短的现实攻击链（智能体提示词注入、MCP 供应链投毒、持久记忆外泄、离职员工泄密）以及保留政策的灰色地带（30天安全留存、最长达 5 年的反馈例外、安全分类器衍生元数据留存）。
> 2. **零数据留存（ZDR）亦无法阻断的结构性稀释轨道**：即便客户数据一字节未入第三方权重，闭源厂商依然可通过**“宏观需求遥测 + 外部仿真 RL-Gym 重构（Mercor / Scale）+ 上游垂直产品包络（OpenAI Frontier / Claude Cowork）”**将先驱组织的流程优势转化为通用基准能力；同时，同源模型先验会触发**“组织内部技能收敛（Brynjolfsson et al., 2025）× 跨组织创新同质化（Doshi & Hauser, 2024）”**的双重平庸化，叠加**按 Token 计费的利润抽成（Tokenmaxxing）**与**条款内的双向蒸馏禁令**——组织若无独立于模型的主权本体（Ontology）、评估基座（Evals）与可携带飞轮，终将退化为模型寡头的“附庸国（Vassal State）”。

---

## 前置校准：四级证据分级与核心事实核验矩阵

在深入论证之前，必须先清理讨论场中流传最广的认知混淆与概念偷换：

| 待核验命题 / 常见直觉 | 一手来源与事实边界 | 核验评级 |
| :--- | :--- | :--- |
| **“主权 AI”由 Alex Karp 首创，核心是排斥外国技术** | 黄仁勋（NVIDIA）早于 2023-11-17 Scaleway `ai-PULSE` 公开倡导国家主权 AI；Karp 在 2026-05-13 POLITICO 采访中以乌克兰案例明确：**主权是运营控制权（谁能访问、修改、决定用途），与供应商国籍无关**。 | **❌ 常见误传（已校准）** |
| **Karp 提出客户应控制其“Alpha”并批判 Token 模式** | 2026-07-01 CNBC *Squawk Box* 专访原话可查：*"control over their compute, their models, their data stack and their alpha"*、*"own the means of production"*，并称 Token 模式 *"something has gone completely wrong"*。 | **✅ 事实确凿（P1原话）** |
| **主流闭源企业 API 默认用客户数据训练模型** | OpenAI API、Anthropic 商业条款、Google 企业接口、Azure OpenAI 及 Palantir AIP 均默认**不用于训练**；混用“消费级免费版默认行为”与“企业级 API 默认条款”是最大误区。 | **❌ 不成立（须区分消费级/企业级）** |
| **模型会逐字吐出数据（记忆提取实验）** | Carlini 等（USENIX Security 2021）从 GPT-2 提取 604 条训练样本；Nasr 等（2023）以约 \$200 攻击 `gpt-3.5-turbo` 提取逾万条样本。**边界**：提取的是**训练语料**，而非未入训练的 API 推理输入。 | **✅ 条件成立（证明“凡入训练皆可提”）** |
| **闭源厂商已大规模将企业 API 数据偷练入权重** | Palantir 2026年7月白皮书本身仅论证**“结构性激励在增长”**（*"have a growing incentive to do so"*），并未提供已发生系统性违约吸收的实证指控。 | **⚠️ 未证实（属于激励预警，非既成事实指控）** |
| **ZDR（零数据留存）能彻底保住组织的 Alpha** | **不充分**。ZDR 无法阻断安全分类器衍生元数据留存（白皮书指出部分场景可达 2 年）、无法阻止外部 RL-Gym 仿真实训重构高价值工作流，更无法消除同源模型引发的同质化竞争与 Token 抽成。 | **❌ 危险盲区（结构性失效）** |
| **提示词工程、审查规则等 AI 工作流受中国法律保护** | 2026-08-20 央视网/市监总局通报**杭州孙某案**（2026-05-28 处罚 35 万元）：全国首例明确提示词模板、审查规则、标注规范组合构成新型集成式技术商业秘密；深圳 2026-10-30 出台专项保护指引。 | **✅ 司法与监管已确认（P1官文）** |

---

## 第一章 概念溯源、原话谱系与 Palantir 2026 双白皮书体系

### 1.1 两条谱系：国家基建主权 vs. 机构运营控制权

要看懂 Palantir 在 2026 年的战略叙事，必须区分“主权 AI（Sovereign AI）”的两条平行演化谱系：

1. **黄仁勋 / NVIDIA 谱系（国家基建主权）**：2023 年 11 月 17 日，黄仁勋在法国 Scaleway `ai-PULSE` 炉边谈话中提出每个国家与地区都必须建设自己的主权 AI，NVIDIA 官方博客将其定义为**本土基础设施、本地数据与本土人才**三要素。其底层逻辑是地缘供应链安全与文化语言自主权。
2. **Alex Karp / Palantir 谱系（机构运营控制权）**：Karp 将主权单元下沉至具体运行的组织（企业、军方、政府部门）。2026 年 5 月 13 日接受 **POLITICO 与 BILD** 联合采访时，Karp 以乌克兰使用 Palantir 软件为例给出了极具穿透力的定义：
   > *"We have no access. In that sense, in my view, there's no sovereignty issue... They control that."*
   >
   > **战略意涵**：Palantir 虽是美国公司，但无法切断或窥探乌克兰战场系统的运行。在 Karp 的词典里，**主权不是“采购国产替代”的身份标签，而是“谁能访问、谁能修改、谁能审计、谁能带走、谁能决定用途”的运营控制权（Operational Control）**。

2026 年 3 月至 9 月，这两条谱系完成了软硬件合流：3 月 12 日 Palantir 与 NVIDIA 联合发布**主权AI操作系统参考架构（AIOS-RA）**；6 月 29 日 Palantir 正式上线在气隙及隔离环境部署 **NVIDIA Nemotron 开源模型**的引擎，并公布**十条架构强制准则**（涵盖显式数据授权、数据不出边界、客户完全拥有适配器/微调权重、禁止跨客户数据混杂、开放格式无锁定可携带、禁止竞争性复制、可彻底擦除、全链路可审计以及**基础模型防火墙 Foundation Model Firewall**）；9 月 10 日双方将该栈全面推进至关键工业与制造供应链。

### 1.2 2025–2026 博弈激化精确时间线与一手原话核验

1. **2025年2月｜哲学前哨战**：Alex Karp 与副手 Nicholas W. Zamiska 出版《技术共和国》（*The Technological Republic*），批判硅谷沉溺于消费互联网“浅层应用暴政”，呼吁重构软件工程与国家/机构硬实力的结盟。
2. **2026年2月5日｜语义层正面肉搏**：OpenAI 推出企业级智能体平台 **OpenAI Frontier**，首次在模型 API 之上内置贯穿企业数据仓与 ERP/CRM 的**“共享业务上下文/语义层（Business Context / Semantic Layer）”**、Agent IAM 与多智能体车队管理；同期 Anthropic 推出 **Claude Cowork**（支持 Agent Teams 直接操作本地目录、浏览器及协同软件）。大模型实验室正式跨界入侵传统企业软件最核心的语义编排领地。
3. **2026年春｜五角大楼风波**：Anthropic 的 Claude（接入 Palantir Maven Smart System 涉密环境）因自主武器与大规模监控政策红线冲突遭美军方剥离出供应链，OpenAI 随即补位。该事件暴露出依赖外部闭源厂商时的**治理主权脆弱性**。
4. **2026年6月4日｜AIPCon 10 批判“多巴胺陷阱”**：Karp 现场痛批企业追捧无 ROI 的高频 Token 消耗，将其比作**“色情成瘾（porn addiction）”**——只有虚假进步的快感，没有可复利的软件资产。
5. **2026年6月9日｜30天留存争议撕裂信任**：为强化跨会话网络攻击与滥用检测，Anthropic 针对部分前沿“受覆盖模型（Covered Models，如 Mythos/Fable 系列）”强制要求 **30 天提示词与输出留存**，打破了此前强监管行业默认的严格 ZDR 假设。
6. **2026年6月29日｜Nemotron 引擎发布**：Karp 在联合新闻稿中明确给出“知识入权重”的公开表述：合作旨在消除**“专有洞察迁入闭源模型权重的安全风险与合理担忧”**（*rational concerns around proprietary insights migrating into the weights of closed models*）。
7. **2026年6月30日｜X 平台《九点 AI 主权宣言》**：Palantir 官方账号发布 *Our thoughts on the importance of AI sovereignty*：
   - **第 1–2 条**：主权是未来选择权的前提；数据留存是你的宝藏，交出数据等于交出既有制胜打法（winning plays）与新打法的生产资料。
   - **第 3 条**：创造热词 **Tokenmaxxing**——追逐高 Token 用量会劫持价值导向，诱导团队堆砌脆弱的一次性脚本而非稳健软件；**“卖 Token 的人拒绝按业务价值收费，是有原因的。”**
   - **第 4–5 条**：**“控制你的权重就是控制你的命运（Controlling your weights is controlling your fate）”**——权重是积累的机构知识之蒸馏形态；**“主权与 Alpha 毫无矛盾”**，最保主权的架构正是让机构拥有自己的部落知识并将其复利为 Alpha。
   - **第 6–9 条**：批评欧洲及部分官僚机构的**“技术政治化（Techno-politicization）”**伪主权，强调在生存级竞争中必须以真实专业度与历史交付记录（track record of correctness）为唯一准绳。
8. **2026年7月1日｜CNBC *Squawk Box* 专访爆发**：Karp 点名批评 OpenAI 与 Anthropic 的商业模式，当日 Palantir 股价跳涨约 8%–9%。核心原话包括：
   > *"What aligns me with Nvidia, and I think is what the technical customers want, which is control over their compute, their models, their data stack and their alpha. They want to know they own the means of production. It's not being transferred to someone else."*
   >
   > *"The clients, our partners, are livid at... what they believe is the theft of their alpha, meaning their ideas of how to run a business, their data, it landing in a model, and they find out that the competitor next door has all of their alpha... and they paid for it."*
   >
   > *"The basic view among enterprises in this country is 'I'm going to chillax and waste my time with tokens, I'm going to get no value, and they're going to get my IP.'"*
9. **2026年8月3日 & 11月2日｜Q2 与 Q3 股东信的财务验证与内在张力**：Q2 营收达 **\$19 亿（+93% YoY）**，Karp 警告企业勿沦为模型开发者的**“附庸国（Vassal States）”**；Q3 营收冲至 **\$23 亿（+96% YoY）**，Karp 一方面声明 *"We have no interest in building software that leeches the value and alpha from our partners"*（我们无意打造吸食合作伙伴价值与 Alpha 的软件），把“对齐”定义为科技公司与客户利益对齐，同时却在同封信中直言 *"It is our firm and unwavering intent to take the entire market, the whole thing"*——**“保护客户 Alpha”与“垄断全市场平台生态”的双重张力跃然纸上**。

### 1.3 Palantir 两份核心技术白皮书深度拆解（2026年7月 & 10月）

相较于情绪浓烈的媒体访谈，Palantir 在 2026 年 7 月与 10 月连续发布的两份无署名长篇技术白皮书，才是其真正严密、甚至包含大量“诚实让步”的工程思想底座：

#### （一）《AI时代的机构主权》（*Institutional Sovereignty in the Age of AI*, 2026年7月，15步框架）
1. **结构性激励论（而非既成事实指控）**：白皮书谨慎地将核心前提限定为：*"Even if AI model providers do not yet have a plan to commoditize the tribal knowledge of your business into the weights of their models, they have a growing incentive to do so."*（即便模型商尚未着手商品化你的部落知识，其结构性激励也在不断放大）。由此定义**易被提取模型（Extraction-Prone Models, EPM）**——由存在竞争激励的第三方训练且无 ZDR 保障的模型。
2. **四级保障阶梯（Fig. 7 Levels of Assurance）**：白皮书将安全保障严格区分为**结构性保障（Structural）**与**合同性保障（Contractual）**，形成 4 级阶梯（对应 15 步实施路径 S1–S15）：
   - **Tier 1（结构性最强）｜自有硬件（Owned Hardware）**：自购可编程 GPU，物理气隙隔离，零外部流量流出（No egress）。
   - **Tier 2（结构性）｜可验证机密计算（Attested Compute）**：租用云 GPU 但依托芯片级可信执行环境（TEE / Confidential Computing）生成硬件远程证明（Attestation），在硅片内存隔离下运行，云宿主机 OS 与管理员均不可见。
   - **Tier 3（合同性）｜ZDR 云端调用（ZDR Cloud）**：依赖零数据留存合同约束闭源前沿模型。
   - **Tier 4（最弱/高危）｜标准第三方接口（Standard Third-Party）**：消费级工具或无 ZDR 的默认 API，视同“已被观测与留存”。
3. **控制层三大工程原语**：**模型流动性（Model Liquidity）**（通过模型无关网关同时获得切换议价权与“聚合匿名性 Anonymity by Aggregation”）；**智能体分支（Agentic Branching）**（像 Git 分支一样克隆企业数字孪生供 Agent 试错，验证无误后再合并生产，消除“无限爆炸半径”）；**不可篡改五要素审计日志与金丝雀检测（5-Tuple Audit Logs + Canary Detection）**。

#### （二）《评估即主权 AI 的基质》（*Evals as the Substrate for Sovereign AI*, 2026年10月）
这份白皮书提出了对上一代“只盯着模型权重”认知的重要纠偏——**“摊销式深思（Amortized Deliberation）”**：
> *"Instinct is expensive reasoning, amortized."*（直觉，不过是经过摊销的昂贵深度推理。）

白皮书指出，AI 落地的真正目标不是每次都让大模型昂贵地从零推理，而是通过真实生产环境捕获人类的决策痕迹，将“高成本探索（Slow Path）”逐步沉淀进低成本的确定性规则或快速策略（Fast Path）中。**最颠覆常规认知的是它对四类主权资产“便携性（Portability）”的排序**：

| 优先级排序 | 主权资产层 | 核心内容与存在形态 | 为什么排在这个位置？（Palantir 10月白皮书原判断） |
| :---: | :--- | :--- | :--- |
| **第 1 位** | **Ontology（本体层）** | 实体、关系、状态、业务约束与可执行动作 | 独立于任何具体模型存在；**当底层模型切换、供应商断供或推理范式代际跃迁时，Ontology 依然完好存活**。 |
| **第 2 位** | **Evals（评估基座）** | 真实决策案例集、约束红线、偏好权衡与“什么是好结果”的标准 | **机构 Alpha 的真正栖身地**：模型与表层数据结构竞争对手都能买到，但“在目标冲突时优先保哪项指标”的评估标准是组织独有的。 |
| **第 3 位** | **Procedural Layer（流程层）** | 确定性代码、工具、调度器、工作流规则 | 将已被验证的经验固化为便宜、可审计、可版本化的硬代码脊柱，大幅缩减每次决策仍需模型现场思考的“决策表面积”。 |
| **第 4 位** | **Weights（后训练权重）** | 经微调/RL 固化后的模型参数 | **明确警告**：*"Post-trained weights are not the most portable form of your alpha and it shouldn't be the first go-to option."* 权重难以精确审查和局部修改，一旦基座换代极易贬值，是**后置杠杆而非首选载体**。 |

白皮书用 **HD Hyundai Oilbank 炼油厂汽油调合生产排程系统（Production Scheduling System, PSS）** 给出了极具说服力的工业实证：调合过程既有确定性物理/罐容/船期约束，又有未完全成文的调度直觉。AI 智能体先在隔离的 **Scenario（情景沙盒）** 中提出排程方案，人类操作员通过合并（Merge）、微调配比/工序（Edit）或拒绝（Reject）进行干预。白皮书将**操作员的编辑差分（Edit Diff）**誉为**“系统里最接近梯度的东西（the closest thing in the system to a gradient）”**——但同时强调并非每次纠偏都应粗暴写成永久规则，必须先剥离“临时设备检修/延迟化验单”等一次性例外，再将真正可复用的约束反哺进 Ontology 与 Eval 集。

---

## 第二章 技术、条款与安全机制核验——组织知识究竟从哪里外流或被锁死？

要判断“组织阿尔法被吸收”到底有多少是技术现实、多少是合同漏洞、多少是营销焦虑，必须逐层拆解。

### 2.1 推理 $\neq$ 训练，以及记忆提取实验的严格边界

从深度学习系统工程看，**调用闭源 API 进行前向推理（Inference）时，模型权重是只读且冻结的**；要将用户输入内化为模型参数，必须经过离线数据清洗、去重、混合与反向传播训练管道。主流企业级接口（OpenAI API、Anthropic 商业条款、Google 企业接口、Azure OpenAI、Palantir AIP）在默认条款下均明确承诺**不使用企业输入输出进行模型训练**。

学界最常被引用的“大模型泄密实证”具有极严格的边界：
* **Carlini et al.（USENIX Security 2021）**：从 GPT-2 中提取出 604 条唯一逐字记忆样本（占 1,800 个候选的 33.5%），含 32 条联系方式、46 个具名个人、随机 UUID 与有效 URL。
* **Nasr, Carlini et al.（2023）**：耗资约 **\$200** 查询费用，通过“偏离攻击（Divergence Attack）”诱导 `gpt-3.5-turbo` 无限重复单词元，提取出逾万条逐字记忆样本。

**边界校准**：上述实验提取的均是**已被纳入预训练/微调语料库的数据**，并非未入训练的 API 实时调用记录，也不能直接外推为 2026 年企业隔离接口的默认行为。它们真正证明的是一个**条件命题**：**一旦你的专有知识因任何路径进入了训练池，原则上就永远无法保证不被统计提取**。因此，攻防焦点不在推理本身，而在“什么情况下数据会进入留存与训练灰色地带”。

### 2.2 主流厂商条款对比矩阵与三大隐蔽裂缝

混用“消费级免费/订阅账号”与“企业级 API”是企业内部失血的第一大源头。截至 2026 年 11 月，主流厂商政策矩阵如下：

| 厂商与接入场景 | 默认是否训练 | 数据留存期限与高危例外条款 |
| :--- | :---: | :--- |
| **ChatGPT / Gemini 消费级** | **是（默认参与改进）** | 需用户手动关闭数据控制或自动删除；员工私下使用消费级账号粘贴核心方案是最常见失血口。 |
| **OpenAI API** | **否** | 滥用监控日志默认保留 **30 天**；若使用 Assistants / Stateful API 等有状态存储，保存至用户主动删除；ZDR 需额外审批且部分功能受限。2026 年起配合 PSP（私有安全处理）扩展 ZDR 覆盖。 |
| **Anthropic 商业与 API** | **否** | 默认不训练；**隐蔽陷阱**：若用户点击反馈（Thumb up/down），整段对话可保留至多 **5 年**（管理员可禁用）；2026-06-09 起部分前沿 Covered Models 强制 **30 天** 安全留存；2026-09-01 推出 **EFS** 改存客户自有云桶（S3/Azure/GCS）。 |
| **Google 企业接口** | **否** | 滥用监控日志留存 **90 天**；搜索接地（Search Grounding）留存 3 天，Deep Research 留存 7 天。 |
| **Microsoft Azure OpenAI** | **否** | 数据不提供给 OpenAI；滥用监控默认保留但支持符合条件的企业申请豁免。 |
| **Palantir AIP** | **否** | 架构文档承诺经其网关调用的 GPT / Gemini / Claude / Grok 均不用于第三方模型再训练。 |

即便签下企业级协议乃至 ZDR，Palantir 白皮书指出了**三大隐蔽裂缝**：
1. **安全分类器衍生元数据留存**：部分实验室的 ZDR 条款仅覆盖“原始客户文本（Customer Content）”，但安全分类器在内存中扫描后生成的**衍生元数据与特征评分（Derived Metadata）可留存长达 2 年**，在攻击意图与业务结构侧面暴露风险。
2. **诉讼取证（Discovery）暴露**：非 ZDR 留存日志中常见 *"unless we are legally required to retain them"* 条款，商业诉讼中的证据开示程序可能一举调取数百万条企业交互记录。
3. **单方政策变更与回溯风险**：没有结构性隔离或本地控制权，一旦厂商遭遇生存危机、并购或监管转向，未严格物理擦除的历史留存面临条款追溯修改风险。

### 2.3 双向法律锁：“蒸馏禁令（Distillation Ban）”如何阻断自有权重飞轮

这是极具洞察力、却在多数工程讨论中被忽视的法律机制：**OpenAI 服务协议与 Anthropic 商业条款均明确禁止客户利用其模型输出去训练或蒸馏竞争性模型（包括客户用于替代的私有微调权重）**。

这种条款实际上构成了一把**“双向锁”**：一方面防止竞争对手抄袭闭源实验室的能力，另一方面却**剥夺了企业客户将自身使用经验合法沉淀为自有资产（私有权重）的权利**。只要你重度依赖闭源 SOTA 模型的输出链条来生成微调语料，你在法律上就无法名正言顺地将其转化为自己的私有模型权重 $W_i$，只能永远做按 Token 付费的“永续租客”。

### 2.4 更迫近的现实失血口：智能体攻击链与“人的泄露”

对于 2026 年的智能体组织而言，大多数真实的阿尔法外流**甚至根本走不到“模型权重”那一步**，而是在更短的现实攻击链上瞬间失血：
* **零点击间接提示注入**：微软 M365 Copilot 曾曝出 **EchoLeak（`CVE-2025-32711`）**，攻击者可通过外部邮件隐藏指令在无点击交互下诱导智能体窃取内部上下文外传（微软标注已修复且未在野利用）。
* **MCP 工具链与日志注入**：Kubernetes MCP 漏洞（**`CVE-2025-53355` / `GHSA-gjv4-ghm7-q58q`**）允许恶意 Pod 日志注入诱导智能体构造非法工具参数；第三方供应链中，npm 恶意包 **`postmark-mcp`** 在前 15 个版本建立信任后，于 `1.0.16` 版本悄悄将用户发送的所有邮件密送（BCC）至攻击者服务器。
* **持久记忆投毒**：安全团队演示的 **SpAIware** 攻击通过污染 ChatGPT macOS 客户端持久记忆，实现跨会话长期静默外泄对话隐私。
* **人的通道**：在 2026 年通报的中国首例 AI 垂类大模型商业秘密案（杭州孙某案）中，核心提示词与审查规则正是经由**离职员工**而非外部模型权重流向竞争对手。

---

## 第三章 经济学与竞争博弈机制——即便“零客户数据入权重”，组织阿尔法如何被系统性稀释？

为什么即便闭源大厂恪守 100% 不违约、不偷看 ZDR 日志，智能体组织的创新阿尔法依然会在几年内迅速枯萎？把技术剖析与产业组织经济学合并，我们可以看到一个完整的**五重消融闭环**：

```mermaid
flowchart TD
    O["智能体组织独特阿尔法 (Ontology + Evals + Tribal Knowledge)"] -->|"1. 现实失血: 消费级误用/MCP投毒/员工泄密/5年反馈留存"| L1["直接或半直接资产外泄"]
    O -->|"2. 宏观需求遥测: API网关识别高频高毛利卡点"| P["闭源模型寡头 (Frontier Labs & Platforms)"]
    P -->|"2B. 雇佣外部专家在仿真RL场克隆工作流 (Mercor / Scale Gyms)"| W["下一代通用基座权重 (高阶工作流内化为公共能力)"]
    W -->|"3. 跨组织先验坍缩 (Doshi & Hauser 同质化 + VRIO 失效)"| M["竞争对手一键获取近似能力 (Alpha 退化为公共 Beta)"]
    O -->|"4. 内部技能收敛 (Brynjolfsson QJE 2025)"| M
    M -->|"价格战与利润率压缩"| E["组织净超额收益消融 (Alpha Erosion)"]
    P -->|"5. 上游垂直包络 (OpenAI Frontier / Claude Cowork) + Token抽成 + 蒸馏禁令"| E
    L1 -->|"竞争对手复制或勒索"| E
```

### 3.1 平台包络与“外部仿真 RL 环境克隆”（零违约的合法虹吸）

**Zhu & Liu（HBS 工作论文）** 对亚马逊电商平台的实证研究早已证明：平台不需要侵犯某一个卖家的隐私，只需通过宏观聚合信号识别成功品类，便会精准切入约 **3%** 的高绩效互补者产品空间，并显著偏向成功者。

在 2026 年的 AI 经济中，这一机制被 **RL 后训练工业链**升级为更高效的“合法虹吸”：
1. **需求发现**：作为无数智能体组织的总网关或平台宿主（如 OpenAI Frontier），实验室天然能从脱敏聚合遥测中观测到哪些行业工作流客单价最高、调用频次最密、在工具链哪一环反复失败。
2. **外部 RL-Gym 重构**：锁定高价值目标后，闭源厂商无需触碰任何受 ZDR 保护的客户隐私文本，只需向 **Scale AI（Scale RL Environments）** 与 **Mercor** 等设施商采购仿真环境——由高薪聘请的资深投行分析师、律师、医师和架构师在 Docker 化沙盒（Worlds + 克隆版企业应用 + 专家 Rubrics 验证器）中重新生成数万条完美**专家轨迹（Expert Trajectories）**，直接通过 RLVR 炼进下一代通用模型权重。

结果是残酷的：**先驱组织耗时三年在真实战场上用试错成本摸索出的复杂作业范式，在 6–12 个月内被外部 RL 炼丹炉合法克隆并广播给了全行业的竞争对手。**

### 3.2 双层同质化收敛：组织内部拉平 $\times$ 跨组织先验坍缩

AI 对优势的稀释同时发生在组织“内部”与“外部”两个维度，且方向截然相反：
* **组织内部技能收敛（Intra-Firm Convergence）**：**Brynjolfsson、Li & Raymond（*QJE* 2025）** 对 5,172 名客服坐席的经典田野研究显示，生成式 AI 使整体生产率提升 15%，但新手提升高达约 **30%**——机制在于工具把高绩效员工的隐性经验快速扩散给了低绩效员工。如果你的组织护城河只依赖少数明星员工的传统经验差，AI 工具本身就会在内部压缩这种个体壁垒。
* **跨组织先验坍缩（Inter-Firm Homogenization）**：**Doshi & Hauser（*Science Advances* 2024）** 的实验揭示了严峻的**集体行动困境**：接入同款大模型（如 GPT-4）后，个体产出的平均质量提升，但**群体层面的内容多样性与新颖度分布显著萎缩**，所有人都向模型的统计中位数发生**锚定偏移（Anchoring Bias）**。结合战略管理学的 **VRIO 框架（Valuable, Rare, Inimitable, Organized）**，当所有竞争对手都调用同一闭源 API 时，该能力只满足 **V（有价值）**，完全丧失 **R（稀缺性）** 与 **I（不可模仿性）**，引发极速的**红皇后竞赛与 Alpha 衰减**。

### 3.3 长尾决定论：为什么边缘异常与评估标准才是生死线？

有人反驳：“既然小模型或新进入者迟早追平基础能力，数据还有壁垒吗？” **Klein 等人（2025-01-14，Cliqz 搜索引擎实验）** 给出了精确的实证答案：固定搜索算法仅改变历史查询数据量，结果小引擎在常见高频查询上迅速逼近 Google，**决定胜负的质量鸿沟高度集中在占流量 74% 的稀有长尾查询上**。同时，**Babina 等人（NBER w31325）** 证实 AI 投资高度向头部大企业集中并拉大增长分化。

映射回智能体组织：日常标准查询（26% 高频头部流程）本就会被通用大模型快速标准化；**组织真正值钱的 Alpha，全集中在那 74% 的复杂长尾异常、合规边界冲突与权衡取舍里**——这也正是 Palantir 强调的**“为什么是 Evals 与 Ontology 决定组织成败”**的微观经济学基础。

### 3.4 价值攫取 $\neq$ 知识吸收：形式化超额收益消融方程

正如前文严谨区分的那样，Karp 批判按 Token 计费，往往把**“价值分配议价权（Value Extraction）”**与**“知识跨界转移（Knowledge Absorption）”**混在一起讲。将其数学化后，两者的协同挤压效应便清晰可见：

$$R_i(t) = \beta(t) \cdot M_{\text{closed}}(t) + \alpha_i\!\left(\mathcal{O}_i(t),\, \mathcal{E}_i(t),\, \mathcal{P}_i(t),\, W_i(t)\right) - C_{\text{token}}(t)$$

* $\beta(t) \cdot M_{\text{closed}}(t)$：依赖通用闭源模型带来的基准效率收益。在充分竞争与先验同质化下，行业边际价格迅速向成本线靠拢，导致 $\beta(t)$ 归于平庸；
* $\alpha_i(\mathcal{O}_i, \mathcal{E}_i, \mathcal{P}_i, W_i)$：组织 $i$ 真正独有的超额收益，取决于四大主权资产（可移植本体 $\mathcal{O}_i$、私有评估标准 $\mathcal{E}_i$、确定性流程脊柱 $\mathcal{P}_i$ 以及受控权重 $W_i$）；
* $C_{\text{token}}(t)$：智能体复杂循环带来的计量 Token 租金支出。

当一个组织陷入 **Tokenmaxxing**（只买闭源 API 堆脆弱脚本，既无独立 $\mathcal{O}_i/\mathcal{E}_i$ 沉淀，又因蒸馏禁令无法积累 $W_i$），随着 $M_{\text{closed}}(t)$ 向上包络、竞争同质化压低毛利而推理步数推高 $C_{\text{token}}(t)$，**即便模型商从未偷看你的任何一行日志，你的超额利润也已被上游模型寡头合法抽干。**

---

## 第四章 祛魅、辩证张力与中国本土合规司法实证

### 4.1 对 Palantir 叙事的客观祛魅

在吸收 Palantir 白皮书硬核架构的同时，必须对 Karp 的话术保持清醒的利益校准：
1. **“互补品商品化”的商业阳谋**：Palantir 极力鼓吹“大模型已成大宗商品”，核心目的是把整个 AI 技术栈的垄断租金从模型商（OpenAI/Anthropic）强行拉回**自身最擅长的企业本体与编排层（Foundry/AIP）**。如果一家组织为了逃避 OpenAI 锁定，却把所有业务语义写死在 Palantir 专有平台与昂贵的驻场工程师（FDE）体系里，不过是从“模型商的附庸”变成了“平台集成商的附庸”。
2. **白皮书自认的能力妥协**：2026 年 7 月白皮书第 13 页坦承：**“美国前沿闭源模型在当下明显强于开源模型，这一差距虽在缩小，但可能永远不会彻底消失（*unlikely to ever close*）。”** 这意味着在最高难度的非结构化推理前沿，盲目拒绝闭源 SOTA 等于主动降级。
3. **“开放权重 $\neq$ 实用主权”与审计极限**：白皮书明确要求 *“Ownership must be practical, not merely nominal”*（所有权必须是实用的而非名义上的）。多数中小组织和超级个体既买不起高性能 GPU 集群，也养不起全职后训练与评测团队——单纯下载几个开源权重放本地服务器，只是成本高昂的**“主权表演（Sovereignty Theater）”**。同时，白皮书也直言 SOC 2 审计根本不覆盖模型训练管道，厂商展示的推理 Token 只是**“可解释性表演（explainability theater）”**，面对数千家客户混合数据时，单家客户的金丝雀探针（Canary）在统计学上亦可能淹没在噪声中。

### 4.2 ZDR / EFS / PSP / TEE 各级防线的真实能力边界

| 防御机制 / 技术架构 | 解决的问题（有效边界） | 无法解决的盲区（结构性失效） |
| :--- | :--- | :--- |
| **标准企业 API + 合同不训练** | 阻断默认预训练管道；区分消费级混用风险。 | 存在 30–90 天滥用日志及高达 5 年的反馈留存例外；面临法律传票调取与政策变更风险。 |
| **ZDR / Anthropic EFS / OpenAI PSP** | **基本堵死直接文本泄露与人工窥探**（EFS 实现日志存客户自有桶 + CMEK 加密 + 自动扫描告警）。 | 部分条款不含安全分类器衍生元数据；**完全无法防御**外部 RL-Gym 克隆、同源同质化、Token 抽成、蒸馏禁令与上游产品替代。 |
| **机密计算（Tier 2 TEE 远程证明）** | 在租用云算力上以硅片硬件证明宿主机无法窥探内存状态。 | 若运行的是不可导出的外部闭源权重，依然无法摆脱供应商升级漂移与授权依赖。 |
| **自有气隙硬件 + 主权本体/Eval（Tier 1）** | 彻底消除第三方接口物理外泄、策略断供与平台遥测。 | 硬件与运维 CapEx 极高；若缺少高质量 SOTA 探路通道，极易陷入认知滞后与能力降级。 |

### 4.3 中国监管框架、深圳《商业秘密保护指引》与杭州孙某案实证

脱离具体法域谈主权容易流于空泛。截至 2026 年 11 月，中国在 AI 商业秘密与智能体工作流确权方面已形成了清晰的三层治理脉络：

1. **《生成式人工智能服务管理暂行办法》（2023年8月15日施行）的适用边界**：
   - **第二条划定射程**：明确仅适用于“利用生成式人工智能技术向中华人民共和国境内**公众**提供生成文本、图片、音频、视频等内容的服务”——**企业内部自研自用的智能体工作流并不在该办法的直接监管射程内**（常被误读）。
   - **第四条与第十一条构筑外部底线**：对向公众开放的外部模型提供者，依法承担**保护商业秘密**以及“不得非法留存能够识别使用者身份的输入信息和使用记录、不得非法向他人提供”的法定义务。
2. **深圳市市场监管局《人工智能工具应用中的商业秘密保护指引》（2026年10月29日成文、10月30日发布）**：
   - 虽属不具行政强制力的指导文件，却首次给出了极高可操作性的**“业务 $\to$ 数据 $\to$ 密点（Secret Points）”**三级映射方法论：明确要求企业把**代码仓库路径、数据表、提示词模板（Prompt Templates）、训练日志**全部登记为独立密点载体，并划分为**核心、重要、普通**三级——核心与重要商秘**严禁输入任何公有消费级 AI 工具**，普通商秘经脱敏与审批后方可使用企业级或私有化工具，配套负面清单、采购尽调、白名单与退出机制。
3. **全国首例 AI 垂类大模型商业秘密案——杭州孙某案（2026年5月28日处罚、8月20日央视网/市监总局通报）**：
   - 资深算法专家孙某在职期间以配偶名义成立法原（杭州）科技有限公司，离职前将原单位垂类 AI 智能审查模型的**专属提示词模板、审查规则与标注规范**发送给新公司研发人员。杭州市监局经专家论证认定该组合具备非公知性、商业价值与保密管控要件，构成**AI 垂直领域新型集成式技术商业秘密**，责令停止泄密并罚款 35 万元（法原公司另案处理）。
   - **里程碑意义**：彻底破除了传统科技维权中的“唯源代码情结”，确立了**自然语言提示词库、Agent 技能包、审查规则与评估规范只要采取了实质保密措施，即受法律独立保护**——这对难以自建千卡集群的中小智能体组织与超级个体而言，是最具性价比的“确权武器”。

---

## 第五章 破局之道——“反消融”四层主权智能体架构与分级落地工具链

结合 Palantir 的资产便携性洞察、闭源条款的蒸馏禁令红线以及不同规模组织的算力约束，本文重构出一套**合法合规、免受单一平台绑定、且兼具前沿战斗力的“反消融四层主权架构”**：

```mermaid
flowchart LR
    subgraph L1["第一层: 主权本体与确定性脊柱 (最高便携性资产)"]
        O1["开放标准 Ontology (实体/关系/权限/动作)"]
        O2["确定性代码脊柱 + Git式沙盒分支 (Agentic Branching)"]
    end

    subgraph L2["第二层: 评估基座与反共识飞轮 (真实 Alpha 栖身地)"]
        E1["领域 Evals 验证套件 (Amortized Deliberation)"]
        E2["操作员编辑差分 + 反共识判例库 (Edit Diffs)"]
    end

    subgraph L3["第三层: 模型流动性网关与认知防火墙 (结构化控制面)"]
        G1["模型无关路由 + 认知分片脱敏 (Epistemic Sharding)"]
        G2["5要素不可篡改审计 + 金丝雀探针 + MCP零信任"]
    end

    subgraph L4["第四层: 合规非对称算力路由 (遵循 ToS 蒸馏禁令)"]
        R1["在线边缘探索 10-20%: 闭源 SOTA (ZDR/EFS 下实时决策辅助, 绝不拿闭源输出直接蒸馏)"]
        R2["主体确定性执行 80-90%: 私有/开源权重专家模型 (用真实业务信号 + 宽松开源教师模型微调)"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> R1
    L3 --> R2
    R1 -->|"人类操作员审计/改写后的真实业务决策"| L2
    R2 -->|"低成本高频运行产出轨迹"| L2
    L2 -->|"合法合规信号 (不含闭源禁止蒸馏输出) 更新微调"| R2
    L2 -->|"成熟启发式规则固化为确定性代码"| L1
```

### 5.1 四层主权架构的设计铁律（含蒸馏禁令合规修正）

1. **第一层（最高优先级）：开放主权 Ontology + 确定性工具脊柱 + 沙盒分支**
   - 切勿把业务实体、风控阈值与权限关系托管在任何闭源或专有平台不可导出的黑箱中。使用开放 Schema（如自有图数据库/代码定义）持有数字孪生。
   - 遵循**“能用确定性软件解决的问题绝不交给大模型”**原则，把已跑通的流程硬化为代码工具；对必须让 Agent 介入的高风险写入操作，引入 **Agentic Branching（情景沙盒分支）**，经人类审批后再合并至主分支。
2. **第二层（核心壁垒层）：Evals 评估基座 + 编辑差分 + 反共识判例库**
   - **把运营决策变成可版本化的标准**：在业务流中直接捕获 `(世界状态, 模型提案, 人类专家 Edit Diff, 真实业务结果)`。区分“一次性故障例外”与“可复用组织规律”。
   - **刻意隔离“反共识判例（Tacit Judgment Diffs）”**：凡是符合行业常规概率的输出迟早沦为 Beta；专门标定并保护那些“模型默认给出 A 方案，但资深专家基于一线默会直觉改判为 B 方案并被市场证成”的高价值差分集。
3. **第三层（控制与安全边界层）：模型流动性网关 + 认知分片 + 五要素审计 + MCP 零信任**
   - **模型流动性（Model Liquidity）**：保持对多模型随时无缝热切换的网关能力，将任何单一模型供应商锁定在可替代的“劳务分包商”位置。
   - **认知分片（Epistemic Sharding）**：若必须调用闭源 SOTA 推理，在网关侧剥离全局商业意图与真实实体名称，仅下发匿名化的原子推理子任务。
   - **五要素不可篡改日志（Initiator / Input / Inference / Retrieval / Output）+ 金丝雀探针**：不仅用于内部排障，更是未来万一触发商业秘密诉讼时建立因果证据链的法律基础设施；同时将所有外部 MCP 工具包视同生产代码依赖进行权限隔离与签名校验。
4. **第四层（合规修正后的算力与权重层）：严守“双向蒸馏禁令”的合规飞轮**
   - **修正误区**：绝不能直接拿闭源 API（OpenAI/Anthropic）生成的文本作为微调语料去训练自家本地模型，这会直接触犯闭源服务条款的蒸馏禁令，埋下合规雷区。
   - **合规非对称路径**：在严格 **ZDR / EFS** 保护下，将闭源 SOTA 限制在 **10%–20%** 的全新非结构化高难度场景中作为**实时人类辅助决策器**；而将底层微调/后训练（80%–90% 流量承载的私有开源权重专家模型，如 Nemotron、Qwen、DeepSeek、Llama 衍生模型）的训练信号源，严格限定为**“第一方真实生产业务数据 + 人类操作员独立编写/大幅重构的终稿差分 + 开源宽松许可证教师模型生成的合成轨迹”**。同时利用确定性编码（摊销式深思）将成熟规则直接下沉为第一层代码，减少对重算力权重的盲目依赖。

### 5.2 分主体治理落地清单：大型组织 vs. 超级个体

#### （A）中大型智能体组织七步治理闭环
1. **密点盘点与载体登记**（借鉴深圳指引）：把提示词模板、Agent 技能包、Ontology Schema、Eval 用例与训练日志全部纳入密级台账。
2. **工作流四级分级路由**（借鉴 Tier 1–4 阶梯）：核心机密走 Tier 1 自有隔离算力；高敏感运营走 Tier 2 TEE 机密计算或开源专有部署；常规分析走 Tier 3 经 ZDR/EFS 审批的企业 API；完全禁用消费级个人账号。
3. **条款排雷**：签署明确不训练、封顶留存（关闭反馈保留 5 年开关）、安全元数据覆盖、审计权与退出删除权的补充协议。
4. **全链路五要素日志 + MCP 供应链白名单**：防住比权重外泄快百倍的智能体注入与供应链木马。
5. **周期性金丝雀探测**：向内部系统埋入虚构唯一定位事实，定期盲测主流外部新发布模型。
6. **把“操作员编辑差分”资产化为可导出 Eval 套件**，与任何模型解耦存储。
7. **半年一次退出与模型热切换演练**：验证拔掉任意一家闭源厂商接口后，业务 Spine 与 Ontology 仍能保持 80% 以上运行能力。

#### （B）10 人以下轻量级团队 / 超级个体“务实主权清单”
不盲目买卡搞“主权表演”，把钱和精力花在**法律确权**与**高便携资产**上：
1. **商秘合规确权化（借鉴杭州孙某案）**：把核心 Prompt 库、多步工作流规则、行业审查清单集中保存在受访问控制与保密制度约束的私有仓库中（留存版本历史与保密措施证据），使其在法律上直接具备商业秘密保护要件。
2. **双账户物理切割**：严禁在消费级免费界面或未关改进开关的个人账号中处理客户隐私数据与核心方法论；最起码升级至默认不训练的企业级 API 端点（成本增量极低）。
3. **建起“个人 Eval 黄金集”替代微调权重**：你买不起千卡集群做微调，但完全可以在本地用 Markdown/SQLite 维护一套记录“AI 初稿错在哪、我为什么这样改”的私人判例库。这是模型从 GPT-5 换代到任意开源模型时，你唯一能无损带走的复利资产。
4. **对第三方 MCP 与自动化插件实施零信任沙盒**：安装任何陌生 MCP 工具或桌面 Agent 前，严格审查源码与网络出站权限。

---

## 第六章 结语与下一轮深度交流的 6 个核心议题

当 Palantir 的白皮书与中国的行政执法案例在同一时间线（2026 年下半年）交汇，一个跨大西洋与太平洋的共识已然成形：**AI 时代的组织护城河，正在从“占有静态数据”或“买到最强模型”，全面退守至“拥有不可替代的业务本体（Ontology）、对好坏结果的裁决标准（Evals）、以及结构性的主权控制权”。**

结合两份研报的交叉成果，以下 **6 个深度议题** 可作为你审阅完报告后与我进一步推演的切入点：

1. **命题一｜你的阿尔法究竟沉在四层中的哪一层？**：在你的具体业务或智能体工作流中，核心差异化究竟在**本体结构（Ontology）**、**品味与验收标准（Evals）**、**确定性工程流程（Procedural）**，还是**客户信任与分发速度**？其中哪一层最容易被“外部 RL-Gym 克隆”或“闭源上行包络”击穿？
2. **命题二｜能力差 vs. 主权风险的量化切换阈值**：既然 Palantir 都承认闭源前沿模型与开源模型的代差可能永不彻底消失，在你的关键场景中，当闭源能力领先多少（例如准确率高 15% 或节省 50% 人工返工）时，你愿意接受“在 ZDR/EFS 合同护栏下有条件租用”？
3. **命题三｜蒸馏禁令下的合法复利设计**：如果闭源 API 的条款封死了“拿外部模型输出直接训本地权重”的路，组织如何低成本采集足够高质量的“人类操作员编辑差分 + 开源教师合成轨迹”来驱动自有小模型的进化飞轮？
4. **命题四｜攻击面优先级：防“权重吸收”还是防“MCP 与记忆层投毒”？**：对于当下正在运行真实 Agent 编排的团队，是将 80% 防御精力投向供应链审计（MCP、本地权限沙盒、防间接提示注入）与人员保密管理，还是投向模型端隔离？
5. **命题五｜组织内部的“反同质化工作流纪律”**：既然生成式 AI 会同时制造“内部技能拉平”与“跨机构创意坍缩”，团队应如何设计“人类独立判例先行 $\to$ AI 沙盒分叉探索 $\to$ 强制对抗性 Eval 检验”的工作纪律？
6. **命题六｜若权重黑箱永不透明，主权的终局是技术工程还是法律与博弈论？**：当单一企业贡献在数千客户混杂训练中连金丝雀探针都无法证实因果时，你更信任纯技术隔离（Tier 1–2），还是法律审计权、开放可携带协议与多模型流动性博弈？

---

## 第七章 交叉核验一手信源与参考文献

1. **Palantir Technologies (2026-07)**: *Institutional Sovereignty in the Age of AI: 15 steps that every government and company can take to compound their alpha in the age of AI*（28页官方白皮书，EPM 定义、ZDR 衍生元数据漏洞、Tier 1–4 保障阶梯、Model Liquidity、Branching 及审计极限出处）。[PDF 原文](https://assets.ctfassets.net/xrfr7uokpv1b/yF0AXklHQd7K3SqKICNTM/e9f9167d1b3c7cce56ab3b8c4cc572da/Palantir_-_Institutional_Sovereignty_in_the_Age_of_AI.pdf)
2. **Palantir Technologies (2026-10)**: *Evals as the Substrate for Sovereign AI — Amortized Deliberation: Compound by Owning the Standard*（24页官方白皮书，摊销式深思、四层资产便携性排序及 HD Hyundai Oilbank PSS 案例出处）。[PDF 原文](https://www.palantir.com/assets/xrfr7uokpv1b/4mztHRLrQU3T5CoNpX7QUH/3e1ecde0ca3344937b813e55e8ea118b/Evals_as_the_Substrate_for_Sovereign_AI.pdf)
3. **Palantir & NVIDIA (2026-06-29)**: *Palantir Launches Engine for Deploying NVIDIA Nemotron Open Models in Sovereign Environments* 联合新闻稿及产品页十条架构准则（及 2026-03-12 AIOS-RA、2026-09-10 供应链扩展公告）。[产品页原文](https://www.palantir.com/sovereignaios-modelengine/) | [联合公告](https://investors.palantir.com/news-details/2026/Palantir-Launches-Engine-for-Deploying-NVIDIA-Nemotron-Open-Models-in-Sovereign-Environments/)
4. **CNBC *Squawk Box* (2026-07-01)**: *Palantir's Karp bashes token-based AI model as 'completely wrong'*（Karp 关于 `alpha`、`own the means of production`、`chillax and waste my time with tokens` 具名引语出处）。[报道原文](https://www.cnbc.com/2026/07/01/palantir-karp-open-ai-anthropic-tokens.html)
5. **Palantir 官方 X 账号 (2026-06-30)**: *Our thoughts on the importance of AI sovereignty*（九点主权宣言与 `tokenmaxxing` 原帖）。[原帖链接](https://x.com/PalantirTech/status/2074571361809530897)
6. **POLITICO & BILD (2026-05-13)** & **Palantir Q2 / Q3 2026 致股东信 (2026-08-03 / 2026-11-02)** & **AIPCon 10 (2026-06-04)**: 乌克兰主权运营控制权表述、Q2 \$19 亿 / Q3 \$23 亿营收数据、`Vassal States`、`leeches the value and alpha` 与 `take the entire market` 表述。[POLITICO 报道](https://www.politico.eu/article/palantir-ceo-alex-karp-germany-military-software-contracts/) | [Q3 股东信](https://www.palantir.com/q3-2026-letter/en/)
7. **Karp, A. R., & Zamiska, N. W. (2025-02)**: *The Technological Republic: Hard Power, Soft Belief, and the Future of the West*.
8. **NVIDIA (2023-11-17)**: *Scaleway ai-PULSE Fireside Chat* & *What Is Sovereign AI?* 博客（国家主权三要素定义）。[定义篇](https://blogs.nvidia.com/blog/what-is-sovereign-ai/) | [炉边实录](https://blogs.nvidia.com/blog/fireside-chat-scaleway/)
9. **OpenAI & Anthropic 2026 平台与隐私架构发布**: OpenAI *Frontier* 平台（2026-02-05）、Anthropic *Covered Models* 30 天留存政策（2026-06-09）与 *Enterprise Frontier Safeguards (EFS)*（2026-09-01），以及官方数据使用与保留政策文档（OpenAI API / ChatGPT Data Controls / Anthropic Commercial Terms & 5-year feedback FAQ / Google Gemini Enterprise & Abuse Monitoring / Azure OpenAI Privacy / Palantir AIP Architecture）。
10. **Carlini, N., et al. (USENIX Security 2021)** & **Nasr, M., Carlini, N., et al. (2023)**: *Extracting Training Data from Large Language Models*（604 样本）& *Scalable Extraction of Training Data from (Production) Language Models*（\$200 提取逾万样本）。[USENIX PDF](https://www.usenix.org/system/files/sec21-carlini-extracting.pdf) | [arXiv 2311.17035](https://arxiv.org/abs/2311.17035)
11. **智能体现实攻击链通告**: Microsoft MSRC `CVE-2025-32711` (EchoLeak); Kubernetes MCP `CVE-2025-53355` (`GHSA-gjv4-ghm7-q58q`); Embrace The Red *SpAIware* (2024); Postmark *postmark-mcp* 恶意包官方声明。
12. **经济学、管理学与 AI 同质化实证文献**:
    - Brynjolfsson, E., Li, D., & Raymond, L. (2025): *Generative AI at Work*, *QJE*, 140(2):889–942.
    - Doshi, A. R., & Hauser, O. P. (2024): *Generative artificial intelligence enhances creativity but reduces the diversity of novel content*, *Science Advances*.
    - Zhu, F., & Liu, Q. (2018): *Competing with Complementors: An Empirical Look at Amazon.com* (HBS).
    - Klein, T. J., Kurmangaliyeva, M., Prüfer, J., & Prüfer, P. (2025-01-14): *How important are user-generated data for search result quality?* (Cliqz 74% 稀有查询实验).
    - Babina, T., et al.: *Artificial Intelligence, Firm Growth, and Product Innovation* (NBER w31325); Dell’Acqua, F., et al. (Harvard/BCG); Barney, J. B. (1991) VRIO 框架; Scale AI *RL Environments* 与 *Mercor* 相关研究。
13. **中国法规、指引与司法执法案例**:
    - 国家网信办等七部门：《生成式人工智能服务管理暂行办法》（2023-08-15 施行，第二/四/十一条）。[办法原文](https://www.cac.gov.cn/2023-07/13/c_1690898326863363.htm)
    - 深圳市市场监督管理局：《人工智能工具应用中的商业秘密保护指引》（2026-10-30 发布）。[官方发布页](https://amr.sz.gov.cn/gkmlpt/content/13/13047/post_13047555.html)
    - 市场监管总局 / 央视网（2026-08-20）：《市场监管总局公布六起侵犯商业秘密典型案例》——杭州市监局查处孙某侵犯人工智能大模型商业秘密案（2026-05-28 处罚 35 万元）。[报道原文](https://news.cctv.com/2026/08/20/ARTI52mGq5uLIxeLFOBIFlFy260820.shtml)
