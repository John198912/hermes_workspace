# 专题研究（一）：Palantir 2026 双白皮书深度解构与思想延展——从 15 步机构主权工程到“摊销式深思（Amortized Deliberation）”

- **系列定位**：主权 AI 与组织阿尔法深度研究系列 · 专题一（理论与工程原语篇）
- **研究日期**：2026年11月17日
- **核心文本底座**：
  1. Palantir Technologies：《*Institutional Sovereignty in the Age of AI: 15 steps that every government and company can take to compound their alpha in the age of AI*》（2026年7月，28页）
  2. Palantir Technologies：《*Evals as the Substrate for Sovereign AI — Amortized Deliberation: Compound by Owning the Standard*》（2026年10月，24页）
- **跨学科延展参照**：硬件可信执行环境（NVIDIA H100/Blackwell GPU TEE 复合远程证明）、认知科学双系统编译（System 2 $\to$ System 1 Distillation, Yu et al. 2024）、交互式编辑偏好学习（PRELUDE/CIPHER, Gao et al. NeurIPS 2024）

> [!IMPORTANT]
> **核心洞察（Core Thesis）**：外界大多只听见了 Alex Karp 在电视访谈中极具攻击性的政治修辞（如“附庸国”“Token 成瘾”），却忽略了 Palantir 工程团队在 2026 年 7 月与 10 月连续抛出的两份技术白皮书才是真正严密的**“机构认知资本论”**。这两份文献构成了一组严丝合缝的递进关系：7 月白皮书回答**“消极自由（防御性主权）”**——如何通过 15 个全栈工程步骤与四级保障阶梯，切断组织部落知识向外部闭源权重外溢的管道；10 月白皮书则回答**“积极自由（生产性主权）”**——当知识留在了组织内部，如何通过“摊销式深思（Amortized Deliberation）”将昂贵、慢速、非确定性的人机现场博弈，持续编译并沉淀为廉价、可审计、跨模型代际存活的**本体（Ontology）、评估基座（Evals）与确定性流程脊柱**。

---

## 第一章 双白皮书的思想演进：从“边界防御学”到“认知摊销经济学”

在 2026 年夏季之前，企业界围绕“主权 AI”的讨论长期停留在粗糙的二元对立中：要么彻底拥抱云端闭源 API 当“算力租客”，要么斥巨资自购服务器搞“物理断网”。Palantir 的两份白皮书之所以具有极高的理论研究价值，在于它们联手打破了三个行业迷思：

1. **打破“主权=闭关自守”迷思**：主权不是拒绝外部前沿模型，而是定义为一套**经济权利与扩展这些权利的选择自由**（*"a set of economic rights and the ability to expand them"*）。
2. **打破“主权=拥有模型权重”迷思**：在 7 月白皮书和 6 月末的九点宣言中，Palantir 仍强调“控制权重即控制命运”；但到了 10 月白皮书，工程团队做出了极其关键的**自我修正与深化**——明确指出**后训练权重（Post-trained weights）反而是四类主权资产中便携性最差、最脆弱的一层**，真正穿越模型生命周期的硬通货是**决策标准（Evals）与业务本体（Ontology）**。
3. **打破“Agent=全自动无人干预”迷思**：将智能体的核心价值从“替人类包揽一切的炫技 Demo”，拉回到**“捕获人类操作员决策尾气（Decision Exhaust）与编辑差分（Edit Diff）的传感器”**。

```mermaid
flowchart LR
    subgraph WP1["2026年7月白皮书: 防御性主权 (Negative Sovereignty)"]
        A1["基础层 (Steps I-III): ZDR 底线与工作流分流树"]
        A2["模型层 (Steps IV-VI): 模型流动性与反激励错位"]
        A3["算力层 (Steps VII-IX): Tier 1-4 物理与TEE证明阶梯"]
        A4["控制层 (Steps X-XV): 细粒度权限/5要素审计/沙盒分支"]
    end

    subgraph WP2["2026年10月白皮书: 生产性主权 (Positive Sovereignty)"]
        B1["情景捕获 (Scenarios): 记录状态与操作员 Edit Diff"]
        B2["评估基座 (Evals Substrate): 提炼机构专属好坏标准"]
        B3["摊销式深思 (Amortized Deliberation): 压缩现场推理表面积"]
        B4["四层资产沉淀: Ontology > Evals > Procedural > Weights"]
    end

    WP1 -->|"守住信任边界, 防止部落知识外泄"| WP2
    WP2 -->|"持续放大内部复利, 降低对外部前沿模型依赖"| WP1
```

---

## 第二章 7月白皮书全解：15 步全栈机构主权工程学（Steps I–XV）

《Institutional Sovereignty in the Age of AI》将企业技术栈切分为**基础决策（Foundations）、模型层（Model Layer）、算力层（Compute Layer）与控制层（Control Layer）**四大板块共 15 个步骤（在白皮书决策树中标记为 `S1` 至 `S15`）。以下提炼其最核心、最易被二手解读遗漏的底层机制。

### 2.1 基础层（Steps I–III）：ZDR 的三大裂缝与“零提取表面”第一问

#### （一）为何“合同承诺不训练”远不等于安全？ZDR 的三大隐蔽裂缝
白皮书第 5–6 页承认，主流闭源模型商在企业合同中名义上已承诺“不拿客户数据训练”且“无人工日常审阅”。但合同措辞往往充满孔洞（porous），即使签署了零数据留存（ZDR），仍存在三个极易被忽视的**附属泄漏向量（Ancillary Vectors）**：
1. **安全分类器衍生元数据留存（长达 2 年）**：白皮书图 1 明确指出，即便在 ZDR 模式下，厂商的安全分类器依然会实时扫描输入与输出；许多实验室的公开 ZDR 条款仅排除“客户原始文本内容（Customer Content）”，却**未排除由内容派生出的元数据（如分类器特征得分、谁在何时针对何种主题发起了何种工具调用模式）**，部分安全系统可将此类数据保留长达 **2 年**。
2. **民事诉讼证据开示（Litigation Discovery）风险**：非 ZDR 合同普遍包含免责尾款——*“除非法律要求我们保留（unless we are legally required to retain them）”*。一旦企业或供应商卷入知识产权、监管或商业纠纷，司法证据开示程序可合法调取云端存储的数百万条历史提示词交互；唯有从不落盘（in-memory only）的严格 ZDR 才能在物理上免于被调取。
3. **谈判杠杆的不对称诱惑**：由于 ZDR 必须逐家厂商单独谈判，高昂的商务与合规沟通成本会诱导企业“为了省事只签一家大模型供应商”——这恰恰掉入了单一供应商锁定的陷阱。

基于此，白皮书给出**易被提取模型（Extraction-Prone Models, EPM）**的严格零信任判据：凡是由**存在替代或竞争结构性激励的第三方训练**、且**未签署严密 ZDR 协议**的前沿模型，一律推定为高危提取源。

#### （二）图 2 决策树被忽视的“灵魂第一问”
在白皮书第 7 页的《AI 工作流决策树》中，紧随 ZDR 审查之后的第一个路由分支并非“选闭源还是选开源”，而是：
> ***"Does this workflow need model inference? If deterministic software solves it, own the tool in your control layer instead — no model, no extraction surface."***
> （这个工作流真的需要大模型推理吗？如果确定性软件就能解决，直接在你自己的控制层写成一个确定性工具——**没有模型，就没有提取表面**。）

这一判断极具工程清醒度：今天大量企业所谓的“Agent 转型”，是把本该用 50 行 SQL、运筹优化器（Solver）或状态机规则就能 100% 精确解决的逻辑硬塞给闭源大模型，既白交了昂贵的 Token 税，又人为制造了不必要的数据暴露面。

### 2.2 模型层（Steps IV–VI）：激励错位、聚合匿名性与“蒸馏死锁”

1. **按 Token 计费背后的激励错位（Step IV）**：白皮书发出了那个著名的反问——*“如果模型供应商的利益真与你一致，为什么他们坚持按 Token 收费，而不是按帮你创造的真实业务价值分成？”* 按量计费使供应商天然受益于冗长的推理链、反复报错重试以及高毛利工作流上的持续抽租。
2. **模型流动性（Model Liquidity）与“聚合匿名性”（Step V & X）**：模型流动性要求同时具备“广泛的候选模型池”与“零摩擦热切换编排器（如 AIP Evolve）”。除了提供商业谈判筹码外，白皮书第 20 页揭示了一个精妙的密码学式副产品——**聚合匿名性（Anonymity by Aggregation）**：如果多家企业通过同一个中立的模型无关控制层访问外部模型 API 端点，单家机构的流量特征就会淹没在汇聚请求池中，使闭源实验室在推理侧难以精准画像特定企业的业务节奏与战略意图。
3. **服务条款“蒸馏禁令”对企业飞轮的阻断（Step VI）**：闭源厂商在服务条款（ToS）中严禁利用其模型输出训练其他模型。白皮书一针见血地指出，这意味着**纯闭源路径在法律上剥夺了企业“将自身日常交互信号沉淀为自有模型参数”的复利权**；而开源权重模型（如 NVIDIA Nemotron）的核心战略价值不仅在于推理单价低，更在于它可合法充当**教师模型（Teacher Model）**，允许机构不受法律掣肘地闭环迭代自有权重。

### 2.3 算力层（Steps VII–IX）：四级保障阶梯与 GPU 机密计算（TEE）硬核机理

白皮书第 15–17 页构建了贯穿全书的**四级保障阶梯（Levels of Assurance）**，核心公理只有一句话：**结构性保障永远优于合同性保障（Structural assurance beats contractual）**。

| 保障等级 | 属性类别 | 算力与运行形态 | 信任根基（Root of Trust） | 适配工作流密级 |
| :---: | :---: | :--- | :--- | :--- |
| **Tier 1** | **结构性（最强）** | **自有可适应硬件（Owned Hardware）** | 物理边界与无外联气隙（Air-gapped, No egress） | 国家涉密 / 企业生死级核心配方与底牌 |
| **Tier 2** | **结构性（次强）** | **可验证机密计算（Attested Compute）** | **硅片级硬件信任根与加密内存飞地（CPU+GPU TEE）** | 不愿承担重 CapEx 但涉及高敏感专有逻辑的核心业务流 |
| **Tier 3** | **合同性（中等）** | **ZDR 云端闭源模型（ZDR Cloud）** | 法律契约、CMEK 客户密钥托管与违规追责威慑 | 需要前沿峰值推理能力的日常内部受控业务 |
| **Tier 4** | **合同性（最弱）** | **标准第三方 API / 消费级界面** | 无实质隔离，默认视作“全程被观测与留存” | 纯公开信息处理 / 离散无上下文的通用商品化任务 |

#### 【深度技术延展】Tier 2 机密计算是如何在租来的云 GPU 上实现“物理级防窥”的？
许多企业误以为“不自己买机房就只能退守到纯靠信任的 Tier 3 合同模式”。事实上，以 **NVIDIA Hopper（H100/H200）与 Blackwell（B200/NVL72）Confidential Computing** 为代表的现代 GPU TEE 技术，已经让“租算力但保结构主权”成为工程现实：
* **双芯片复合飞地**：主机侧由 **Intel TDX** 或 **AMD SEV-SNP** 构建机密虚拟机（CVM），GPU 侧由片上安全微控制器（SEC2 硬件信任根）锁定安全态；**HBM 显存内的模型权重、提示词文本、RAG 检索片段与动态 KV-Cache 全程加密存储**，跨越 CPU-GPU 的 PCIe 总线及多卡互联的 **NVLink / NVSwitch** 通道亦全部实施硬件级加密，即使云厂商宿主机内核（Hypervisor）被攻破或管理员恶意抓包，看到的也只是乱码。
* **远程证明门控密钥释放（Attestation-Gated Key Release）**：在业务启动前，GPU 通过 SPDM 协议生成包含固件、驱动与容器镜像哈希值的硬件签名证明（Attestation Quote）；唯有企业本地的密钥管理系统（KMS）校验签名链完全匹配黄金基准值后，才会将解密私有权重与业务数据的密钥注入飞地内存。
* **真实性能代价**：实测表明，在 TensorRT-LLM 等现代推理引擎优化下，开启 GPU TEE 机密计算的推理吞吐损耗已收敛至 **1%–7%**（主要集中在 Prefill 阶段的 PCIe 加密传输开销，高并发批处理下可进一步摊薄）。这为无力自建数据中心的中大型机构提供了极具性价比的“准物理主权”折中解。

此外，Step VIII 还提出了一个极富远见的硬件观——**算力硬件的可适应性（Adaptable Hardware）**：从稠密 Transformer 向长链推理模型（Reasoning Models）的范式迁移证明，过度针对某一代特定算子固化的窄专用 ASIC 芯片极易在算法架构突变中报废；保持通用可编程 GPU 架构，本质上是算力层的“流动性主权”。

### 2.4 控制层（Steps X–XV）：对象级权限、五要素审计与“组织级分支”

1. **数字孪生权限模型对商业秘密司法确权的隐藏价值（Step XI）**：传统数据仓按“库—表—行”设权限，与真实组织按“人—角色—业务目的”运转严重脱节，导致 Agent 往往要么寸步难行、要么获得远超普通员工的超管读取权限。白皮书第 21 页点出一个精妙的法律关联：**在各国商业秘密侵权诉讼中，法院审理的第一道门槛就是“权利人内部是否对该信息采取了与商业价值相称的合理保密访问控制”**——把权限直接绑定在 Ontology 业务对象与角色关系上，既防住了 Agent 越权，又天然生成了无懈可击的司法保密要件证据。
2. **五要素不可篡改签名日志（Step XII）**：每一笔推理交互必须以只增不改（Append-only）的签名流记录五个原子维度：**① 发起者（Initiator：用户或 Agent 身份角色） $\to$ ② 输入（Input：精确 Prompt 哈希、工具调用及参数） $\to$ ③ 推理路由（Inference：模型版本及是否走 ZDR 通道） $\to$ ④ 检索对象（Retrieval：触碰了哪些 Ontology 实体与行记录） $\to$ ⑤ 产出动作（Output：返回文本或写入系统的副作用）**。
3. **像分叉代码库一样“分叉整个组织”（Step XIV: Build by Branching）**：这是整本 7 月白皮书最惊艳的架构设计。过去企业面对自主 Agent 陷入两难：不给写权限，Agent 只是聊天玩具；给了生产库写权限，Agent 一次幻觉就可能引发“无限爆炸半径”的业务灾难。Palantir 的解法是将软件工程的 `git branch` 概念提升至企业数字孪生层——**Agent 在隔离的组织状态分支（Scoped Sandbox Branch）上自由创建实体、修改排程、触发工作流动作；经自动化规则校验或人类操作员确认安全后一键 `Promote` 合并回主生产状态，若出错则直接 `Discard` 丢弃分支，生产主干毫发无损**。可逆性（Reversibility）直接转化成了组织大胆启用自主智能体的速度优势。

---

## 第三章 10月白皮书全解：“摊销式深思”与评估基座（Evals Substrate）

如果说 7 月白皮书造好了保险箱，那么 2026 年 10 月发布的《Evals as the Substrate for Sovereign AI》则彻底回答了**“保险箱里到底该装什么、怎么让它自己生利息”**。

### 3.1 批判“Agentic Demoware”与四象限工作流分类学

白皮书开篇便对硅谷泛滥的“全自动智能体演示（Agentic Demos）”开火：最常见的反模式是让大模型一次性吞下全部模糊需求、吐出几十套看似华丽的方案，却逼着一线业务员自己去大海捞针般核查排雷。这不仅没有减负，反而制造了高昂的验证负担。真正的生产级 AI 应当是**“操作员穿在身上的动力装甲（a suit the operator wears）”**——把价值衡量单位从“模型多聪明”彻底切换到**“操作员做出一个可靠业务决策的速度与把握提升了多少”**。

为此，白皮书纠正了业界将“可重复/自适应”与“确定性/非确定性”简单画等号的错误，揭示了真实业务流的复合光谱：

| 系统维度 | 核心特征 | 典型工业案例（源自10月白皮书） | 模型与确定性代码的配比策略 |
| :--- | :--- | :--- | :--- |
| **可重复主导型（Repeatable）** | 规则、物理约束或标准操作程序占主体，追求高吞吐一致性 | **船舶售后备件自动报价系统**：整合 BOM 物料清单、采购历史与维修日志，将报价周期从数天压缩至数分钟 | **90% 确定性定制工具脊柱**精准匹配零件；**仅当出现新型冲突案例（10%）时**才唤醒大模型推理介入 |
| **自适应发现型（Adaptive / Discovery）** | 依赖深层直觉、未知欺诈拓扑或非结构化长尾假设，规则难以穷举 | **全美医保欺诈调查驾驶舱（Claim Fraud Cockpit）**：面对每年逾 1,000 亿美元医保欺诈，用长程 Agent 交叉扫描处方网、黑名单与理赔单 | 允许模型非确定性发散以生成**可检验欺诈假设（容忍合理假阳性）**，但严格隔离“观测事实”与“模型推断”，交由调查员拍板；**昨日的开放调查模式，一旦证实即可固化为明日的确定性拦截规则** |

### 3.2 核心理论突破：摊销式深思（Amortized Deliberation）

白皮书第 10–11 页与第 18–19 页提出了一个足以载入企业 AI 工程史册的核心概念——**摊销式深思（Amortized Deliberation）**：

> ***"Instinct is expensive reasoning, amortized... The outer circle — the whole business problem — does not get smaller. What changes is how much of that problem still has to be reasoned through on every run."***
> （直觉，本质上是被分期摊销了的昂贵推理……外部大圆——即整个业务问题的总复杂度——并不会变小；真正改变的，是在每一次日常运行中，还有多少面积需要当场重新绞尽脑汁去推理。）

这与诺贝尔经济学奖得主丹尼尔·卡尼曼（Daniel Kahneman）的**双系统理论**以及近年机器学习前沿的 **System 2 $\to$ System 1 编译研究（如 Yu et al., *Distilling System 2 into System 1*, arXiv:2407.06023）** 形成了完美的跨界共振：
* **绿地初态（Greenfield State）**：系统毫无程序记忆，几乎整个业务圆盘都是“橙色区域（Slow Path）”——每一次排程、每一次核保都必须消耗昂贵的大模型推理 Token 和资深专家脑力从头推演。
* **两条摊销转化通道（Turning Orange into Blue）**：一旦某类困难案例的推理结果经实战验证有效，机构就有两条路径将其“编译”进无需重复思考的“蓝色已决区域（Fast Policy）”：

| 对比维度 | 通道一：手工编码入确定性层（By Hand, into Code） | 通道二：后训练蒸馏入模型权重（Distilled, into Weights） |
| :--- | :--- | :--- |
| **认知转化机制** | 操作员做出判断 $\to$ 工程师进行**第二轮人类抽象推理** $\to$ 写成代码规则、Ontology 约束或工具逻辑 | 收集重复案例、操作员偏好与验证轨迹 $\to$ 机械化生成训练信号 $\to$ 微调/RL 更新快速模型权重 |
| **可审查性与确定性** | **极高**（离散、显式、可逐行审计、可精确辩论、可秒级回滚与局部修改） | **较低**（分布式隐含在十亿级浮点数参数中，黑箱不透明，局部修补易引发灾难性遗忘） |
| **泛化半径（Reach）** | 较窄（仅在规则被显式覆盖的边界内精确生效） | **极广**（可跨相似情境捕捉难以用语言穷举的微妙高维直觉） |
| **工程转化吞吐（Throughput）** | 较慢（每条规则需数天至数周工程排期） | 持续吸收生产决策流批处理演进，但**高度依赖严密的外部 Eval 套件看护边界** |

**稳态目标（Steady State）**：通过持续摊销，业务圆盘的绝大部分收缩为“确定性代码脊柱 + 类型化连接点（Typed Junctions） + 轻量快速权重”，只有最核心、真正前所未见的目标冲突与突发异动才留给“人类专家 + 慢思考前沿模型”。**机构并没有少解决任何业务难题，但它不再为已经想明白过一次的问题重复支付高昂的算力税与时间税。**

### 3.3 双嵌套飞轮与 HD Hyundai Oilbank 炼油排程（PSS）深度剖析

为了展示“摊销式深思”如何在真实重工业现场运转，10 月白皮书详细拆解了 **HD Hyundai Oilbank 炼油厂汽油调合生产排程系统（Production Scheduling System, PSS）**（第 14–19 页）：

1. **业务复杂性结构**：汽油调合必须同时满足三类硬软交织的约束——① 中间组分调合出特定辛烷值/化学指标的成品油；② 精准衔接油轮船期与出货订单窗口；③ 严防各中间储罐突破上下液位安全报警红线。两家炼油厂哪怕买来一模一样的储罐、物理方程和顶尖大模型，收益依然天差地别——**因为真正的 Alpha 藏在“当船期延误与储罐高液位冲突时，究竟哪条软约束可以先让步、为什么”的编码经验里**。
2. **Scenario 沙盒与“编辑差分即梯度”**：Agent 读取当前库存、船期与罐容状态后，不在生产系统直接下令，而是在隔离的 **Scenario** 中提交一份排程草案。人类调度员审阅后做出三种响应之一：**合并（Merge）**、**修改（Edit：调整调合比例或工序顺序）** 或 **拒绝（Reject）**。
   > ***"The edit diff is the closest thing in the system to a gradient."***
   > （操作员的编辑差分，是整个业务系统里最接近数学“梯度”的东西。）
   
   这一洞察与学术界 **Gao et al.（NeurIPS 2024，PRELUDE / CIPHER 框架）** 提出的“从用户自然编辑行为中反向推断上下文潜在偏好描述”完全契合：相比冷冰冰的“点赞/点踩（Thumbs-up/down）”二元弱信号，**“AI 原提案 $y_0$ vs. 专家修改后终稿 $y^*$”的精确结构化差分 $\Delta(y_0, y^*)$，精准标定了当前系统已知边界与人类高阶隐性判断之间的误差向量**。
3. **内外双速嵌套环（Two Nested Loops）与防污染纪律**：
   - **内环（Inner Loop — 快速巩固）**：在既有状态表征框架下，利用经审核的案例与反馈持续收紧启发式策略或蒸馏快速模型权重——*“内环让系统在它已经能看见的维度上做得更好”*。
   - **外环（Outer Loop — 表征升维）**：当操作员的反复编辑暴露出系统根本缺少某个关键感知维度（例如：传感器未接入某项化验延迟状态，或 Ontology 漏掉了某种管线清洗耦合关系）时，触发工程师介入修改底层状态对象（State Object）与编码器——*“唯有外环能让系统看见以前看不见的新维度”*。
   - **严防“噪声规则化”**：白皮书第 17 页特别警告，**绝不能把每一次人类编辑都无脑转成永久规则**！一次手动改排程可能只是因为某台泵临时检修、某份实验室化验单迟到、甚至只是当班调度员的个人操作习惯。必须经过独立验证集回测与版本化审批，把“一次性异常（One-off Exception）”“数据质量缺陷”与“真正可复用的机构标准”严格剥离。

---

## 第四章 颠覆性重排：为什么“后训练权重”在主权资产中排倒数第一？

综合两份白皮书，Palantir 给出了一个极具反直觉冲击力、却经得起严酷工程检验的结论——**机构主权资产的四层便携性（Portability）与耐久性金字塔**：

$$\text{Ontology（本体）} \succ \text{Evals（评估标准）} \succ \text{Procedural Layer（确定性流程层）} \succ \text{Post-Trained Weights（后训练权重）}$$

为什么许多狂热鼓吹“每家企业都去微调一个专属大模型”的技术路线在 2026 年撞得头破血流？
1. **权重的代际折旧率极高**：今天基于某款 70B 开源基座耗费数十万美元微调出的专属权重，3 个月后一旦新一代架构（例如从稠密架构转向新型混合推理架构）发布，旧适配器与权重几乎无法无损迁移，必须推倒重训。
2. **权重的不可局部手术性**：当监管法规或公司风控政策在某天上午突然修改了一条阈值，写死在 Ontology 或 Procedural Layer 里的约束可以在 5 分钟内精确改写并通过回归测试；而隐式散布在权重矩阵里的行为偏好却无法精准“抠除”。
3. **Evals 才是权重的“母体（Substrate）”**：只要你手里完整握有 **Ontology（业务世界的结构化表达）** 和 **Evals（数千个包含真实边缘情境、编辑差分与好坏判准的黄金测试集）**，无论明天全球最强或最便宜的模型换成哪一家，你都能在 48 小时内自动跑完基准验收、重新编译路由策略甚至重新蒸馏出一版新权重。

> [!TIP]
> **对组织架构师的终极启示**：所谓 AI 时代的“拥有生产资料”，第一顺位不是囤积显卡或迷恋微调参数，而是**建立一套在日常生产流中自动截留“人类专家编辑差分”、并将其持续提纯为开放可导出 Ontology 与 Eval 套件的工程飞轮**。守住了这两样母体资产，模型就永远只是你随时可插拔的耗材；丢掉了这两样资产，哪怕模型跑在你自家机房里，你的组织依然没有产生真正的智能复利。

---

## 参考文献与一手来源索引

1. Palantir Technologies (2026-07): *Institutional Sovereignty in the Age of AI: 15 steps that every government and company can take to compound their alpha in the age of AI*. [官方白皮书 PDF](https://assets.ctfassets.net/xrfr7uokpv1b/yF0AXklHQd7K3SqKICNTM/e9f9167d1b3c7cce56ab3b8c4cc572da/Palantir_-_Institutional_Sovereignty_in_the_Age_of_AI.pdf)
2. Palantir Technologies (2026-10): *Evals as the Substrate for Sovereign AI — Amortized Deliberation: Compound by Owning the Standard*. [官方白皮书 PDF](https://www.palantir.com/assets/xrfr7uokpv1b/4mztHRLrQU3T5CoNpX7QUH/3e1ecde0ca3344937b813e55e8ea118b/Evals_as_the_Substrate_for_Sovereign_AI.pdf)
3. Palantir Technologies (2026-06-29): *Open Model Engine — 10 Architecture-Enforced Model Training Guidelines*. [官方架构页](https://www.palantir.com/sovereignaios-modelengine/)
4. NVIDIA Corporation (2024–2026): *NVIDIA Confidential Computing on Hopper H100 & Blackwell Architecture: Attestation, SPDM, and Trusted Execution Environments for LLM Inference*.
5. Yu, P., Xu, J., Weston, J., & Kulikov, I. (2024): *Distilling System 2 into System 1*. [arXiv:2407.06023](https://arxiv.org/abs/2407.06023)
6. Gao, G., Taymanov, A., Salinas, E., Mineiro, P., & Misra, D. (2024): *Aligning LLM Agents by Learning Latent Preference from User Edits* (PRELUDE / CIPHER), *Advances in Neural Information Processing Systems (NeurIPS 2024)*. [arXiv:2404.15269](https://arxiv.org/abs/2404.15269)
