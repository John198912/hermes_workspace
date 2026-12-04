# 专题研究（三）：智能体组织“反消融”工程蓝图——四层主权架构、认知分片协议与分规模落地工具链

- **系列定位**：主权 AI 与组织阿尔法深度研究系列 · 专题三（系统架构与实战落地篇）
- **研究日期**：2026年11月17日
- **工程目标**：在不采购昂贵专有中间件（如 Palantir Foundry）、不触犯闭源模型服务条款（蒸馏禁令）、亦不牺牲前沿推理峰值能力的前提下，用**开放协议与模块化工程栈**构建一套能持续沉淀组织独有 Alpha 的主权智能体系统
- **关键算法与协议支撑**：隐私意识委托协议（PAPILLON, Li et al., NAACL 2025）、编辑潜在偏好学习（PRELUDE / CIPHER, Gao et al., NeurIPS 2024）、双系统认知编译（System 2 $\to$ System 1 Distillation, Yu et al., 2024）、写时复制沙盒分支（Copy-on-Write Digital Twin Branching）

> [!IMPORTANT]
> **工程总纲（Architectural Manifesto）**：前两份专题证明，纯租用闭源 API 会滑向“同质化与价值抽干”，而盲目投靠专有全栈平台或无脑自建千卡集群则会掉入“新宗主锁定”或“主权表演”。真正的破局之道遵循十二字工程哲学——**“本体内敛、算力流动、差分复利”**：
> 1. **本体与标准内敛（Own the Substrate）**：业务实体、动作约束与好坏裁决标准（Evals）必须以 100% 开放可迁移的代码/数据库格式握在自己手里；
> 2. **模型与算力流动（Swap the Muscle）**：通过三段式认知分片（Epistemic Sharding）安全借力闭源 SOTA 模型的顶峰智商，但随时保持零摩擦热切换能力；
> 3. **差分与偏好复利（Compound the Delta）**：把人类专家对智能体提案的每一次编辑修改（Edit Diff）当作系统真正的“梯度”，合法合规地持续编译进确定性代码脊柱与私有轻量模型。

---

## 第一章 全景架构：零专有锁定的“四层反消融主权智能体栈”

以下架构完全基于开源/通用工业组件设计，任何规模的工程团队均可按需裁剪落地，彻底免除单一模型商或单一平台商绑定：

```mermaid
flowchart TD
    subgraph Layer1["第一层: 开放主权本体与可逆分支层 (Open Ontology & Branching Spine)"]
        L1A["开放语义存储: PostgreSQL + pgvector / Apache Iceberg + LinkML Schema"]
        L1B["确定性工具脊柱 (Deterministic Solvers / SQL / 规则引擎)"]
        L1C["写时复制情景分支引擎 (CoW Scenario Sandbox: Fork -> Validate -> Merge/Discard)"]
    end

    subgraph Layer2["第二层: 评估基座与反共识判例层 (Evals & Contrarian Alpha Vault)"]
        L2A["生产决策轨迹库 (DecisionScenarioTrace: 状态 + 提案 + Edit Diff + 业务结果)"]
        L2B["四向归因分拣器 (可复用约束 / 隐性偏好 / 数据缺陷 / 一次性异常)"]
        L2C["PRELUDE/CIPHER 偏好检索器 + 反共识黄金判例账本 (Contrarian Ledger)"]
    end

    subgraph Layer3["第三层: 模型流动性网关与认知防火墙 (Liquidity & Epistemic Firewall)"]
        L3A["PAPILLON 三段式认知分片代理 (本地小模型脱敏抽象 -> 远端推理 -> 本地回填)"]
        L3B["量化租买路由器 (基于能力差 Delta Q 与泄密风险成本动态分流)"]
        L3C["哈希链5要素审计日志 + 金丝雀水印 + MCP容器零信任沙盒"]
    end

    subgraph Layer4["第四层: 合规认知摊销与双速算力池 (ToS-Compliant Compute & Distillation)"]
        L4A["慢思考探索池 10-20%: 闭源前沿 SOTA (严守 ZDR/EFS, 仅作在线实时辅助)"]
        L4B["快思考收割池 80-90%: 私有/TEE托管开源权重模型 (Qwen / DeepSeek / Nemotron)"]
        L4C["合法后训练流水线 (仅用第一方真值 + 人工终稿 + Apache/MIT开源教师蒸馏)"]
    end

    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> L4A
    Layer3 --> L4B
    L4A -->|"匿名原子推理结果回填"| L3A
    L3A -->|"生成沙盒候选提案"| L1C
    L1C -->|"捕获人类专家审批与 Edit Diff"| L2A
    L2B -->|"规则硬化 (By Hand into Code)"| L1B
    L2B -->|"合法训练信号 (无闭源ToS污染)"| L4C
    L4C -->|"周期性更新 LoRA / RLVR 快权重"| L4B
```

---

## 第二章 第一层工程规范：开放主权本体与可逆沙盒分支

### 2.1 用代码化开放 Schema 替代黑箱 Ontology

Palantir Foundry 的威力在于将散乱表数据映射为“名词（Objects）+ 动词（Actions）+ 权限约束（Constraints）”。要获得同等威力却不被专有平台锁死，核心做法是**“Ontology-as-Code（本体即版本化代码）”**——使用 `YAML / JSON Schema`（如开源建模标准 LinkML 或 Pydantic 领域模型）在自有 Git 仓库中显式声明业务世界，底层直接挂载于 `PostgreSQL` 或开放表格式 `Apache Iceberg` 之上：

```yaml
# 开放主权本体定义示例 (ontology/supply_chain_order.yaml) — 100% 归属组织自有 Git 仓库
object_type: PurchaseOrderAdjustment
sensitivity_tier: "★★_IMPORTANT_SECRET"   # 对齐深圳商秘指引星级标识
primary_key: order_id
properties:
  supplier_tier: { type: enum, values: [CORE, BACKUP, SPOT] }
  inventory_days_cover: { type: float, min: 0 }
  contract_penalty_clause: { type: string, redact_on_external_llm: true } # 认知分片自动脱敏字段

hard_constraints:
  - id: HC_001
    expression: "proposed_safety_stock >= min_buffer_by_tier[supplier_tier]"
    enforcement: DETERMINISTIC_BLOCK       # 确定性硬拦截，绝不交由大模型概率判断

governed_actions:
  - action_id: reroute_shipment
    execution_mode: SCENARIO_BRANCH_ONLY   # 强制先写入沙盒分支，禁止直接写生产主表
    required_approver_role: SENIOR_PLANNER
```

### 2.2 确定性脊柱优先与“写时复制（Copy-on-Write）”状态分支

1. **确定性守门员（Deterministic Gatekeeper）**：在工作流入口设立硬路由规则——凡属精确算术、库存平衡、合同固定罚则计算、权限校验，一律由 Python/SQL/运筹求解器（如 OR-Tools）直接执行（**零 Token 消耗、零外部提取面**）；仅当遇到非结构化冲突（如供应商突发停产邮件与多订单优先级权衡）时，才构造局部上下文唤醒智能体。
2. **轻量级 Agentic Branching 实现方案**：无需复杂的重量级平台，在关系型数据库或状态存储中引入 `branch_id`（主生产态为 `main`，每次 Agent 任务自动生成 `scenario_<uuid>` 写时复制叠加层）：
   - Agent 所有的工具调用副作用（新增排程、修改报价参数、草拟外发函件）仅写入 `scenario_<uuid>` 增量表；
   - 自动化验证器（Hard Constraints）先在分支上跑通物理与合规测试；
   - 界面向人类操作员并排展示 `main` 与 `scenario_<uuid>` 的结构化状态对比；操作员点击批准或手工微调后，事务原子提交（`Promote`）至 `main`，同时自动触发第二层的编辑差分捕获器。

---

## 第三章 第二层工程规范：编辑差分提纯（PRELUDE/CIPHER）与反同质化纪律

### 3.1 生产级 `DecisionScenarioTrace` 与四向归因分拣

为了把 Palantir 10 月白皮书提出的 *“操作员编辑差分是最接近梯度的信号”* 落到实处，数据库必须摒弃只存最终结果的做法，完整持久化以下四元组记录：

```json
{
  "trace_id": "tr_20261117_8841",
  "world_state_snapshot_hash": "sha256:9f82c...",
  "agent_proposal": { "blend_ratio": [0.45, 0.55], "ship_window_shift_hours": 0 },
  "operator_final_decision": { "blend_ratio": [0.38, 0.62], "ship_window_shift_hours": 6 },
  "structured_edit_diff": {
    "changed_fields": ["blend_ratio", "ship_window_shift_hours"],
    "operator_reason_tag": "IMPLICIT_PREFERENCE",
    "operator_note": "冬季寒潮预警下宁可承担6小时滞期费，也要压低高凝点组分比例防管线凝堵"
  },
  "downstream_outcome_verified": { "success": true, "net_margin_saved_usd": 42000 }
}
```

每周或双周由领域负责人配合离线分析脚本，将采集到的编辑差分严格分拣入**四个桶**，防止噪声污染系统规则：
1. **`REUSABLE_CONSTRAINT`（可硬化硬约束）** $\to$ 直接由工程师写入第一层 `hard_constraints` 代码，永久摊销推理成本；
2. **`IMPLICIT_PREFERENCE`（情境依赖型软偏好）** $\to$ 注入 **PRELUDE / CIPHER 检索飞轮**与 Eval 黄金测试集；
3. **`DATA_DEFECT`（底层感知盲区或脏数据）** $\to$ 触发外环（Outer Loop）修复数据管道（例如：自动接入气象寒潮预警 API，让系统下次“自己看见”寒潮）；
4. **`ONE_OFF_EXCEPTION`（临时检修/偶发特批）** $\to$ 仅归档备查，**严禁进入提示词规则或微调训练集**。

### 3.2 零微调即时复利：基于 PRELUDE / CIPHER 的上下文偏好对齐

对于尚无必要启动重型模型微调的团队，可直接采用 **Gao et al.（NeurIPS 2024）提出的 PRELUDE / CIPHER 算法机制**实现轻量级主权复利：
* 当操作员完成一次编辑修改 $(x_t, y_{\text{agent}}, y_{\text{user}})$ 后，使用本地受控模型对比 $y_{\text{agent}}$ 与 $y_{\text{user}}$ 的差异，自动归纳出一条针对当前情境特征 $x_t$ 的**潜在偏好规则描述 $p_t$**（如上例中的冬季低温防凝堵权衡准则），连同 $x_t$ 的向量嵌入存入私有 `pgvector` 偏好库；
* 当未来遇到相似业务情境 $x_{\text{new}}$ 时，系统自动检索最相近的 $k$ 条历史验证偏好 $\{p_{i_1}, \dots, p_{i_k}\}$ 动态拼入执行上下文。实验证明，这一机制无需触碰任何底层模型权重，即可大幅压降后续人工编辑距离，且**100% 偏好资产以人类可读、可随时编辑修改的明文形式留在本地数据库**。

### 3.3 破解 Doshi & Hauser 同质化魔咒：“人类先行分叉协议（Divide-Before-AI）”

针对实证研究揭示的“团队过早看大模型建议会导致集体创意向统计均值坍缩（Artificial Hivemind）”，在高价值创新环节（如核心产品定义、投资立项、差异化内容主旨策划、非对称商业谈判方案）必须执行刚性的组织操作纪律：
1. **静默盲写阶段（Human Cold-Start）**：在唤醒任何闭源大模型之前，核心负责人必须先独立写下 3 条基于一线体感与反共识直觉的原始判断锚点；
2. **对抗性沙盒碰撞（Adversarial Red-Teaming）**：禁止对 AI 发问*“请帮我写一份某某方案”*（必然得到行业平庸均值 Beta）；改为指令智能体扮演**严苛的魔鬼代言人**，仅利用其算力检索反例、压力测试上述人类原创判断的逻辑漏洞；
3. **建立“反共识黄金账本（Contrarian Alpha Ledger）”**：专门收录那些“主流闭源模型默认强烈反对或未曾想到，但本组织坚持执行并取得超额回报”的真实判例——**这本账本就是组织抵御行业 Beta 化最坚硬的灵魂资产**。

---

## 第四章 第三层工程规范：PAPILLON 认知分片协议、量化路由与智能体零信任

### 4.1 认知分片与隐私委托：如何安全“白嫖”闭源 SOTA 推理而不泄密？

当遇到本地开源模型算不准的复杂长尾难题，必须借用外部闭源前沿模型（如顶级 GPT / Claude / Gemini）时，如何防止专有商业意图、核心客户与底价参数外泄？

哥伦比亚大学团队在 **NAACL 2025 发表的 PAPILLON 框架（*Privacy Preservation from Internet-based and Local Language Model Ensembles*, Li et al., arXiv:2410.17127）** 提供了经严格基准验证的工程范式（在 PUPA 真实隐私基准上保留 **85.5%** 的前沿模型输出质量，同时将敏感信息泄露率压降至 **7.5%**）。我们将该思想扩展为企业级的**三段式认知分片协议（3-Stage Epistemic Sharding Protocol）**：

```mermaid
sequenceDiagram
    participant Op as "内部业务系统 / Ontology"
    participant Local as "本地可信代理模型 (7B-32B 私有部署)"
    participant Guard as "确定性正则与密点脱敏网关"
    participant Cloud as "外部闭源 SOTA 模型 (ZDR/EFS 端点)"

    Op->>Local: 1. 传入含核心商秘的完整问题 (含真实客户名/底价/私有工艺上下文)
    Local->>Local: 2. 问题同构抽象与分解 (剥离商业语境, 改写为匿名数学/逻辑/通用结构化子问题)
    Local->>Guard: 3. 提交改写后的无上下文原子查询 Prompt_sanitized
    Guard->>Guard: 4. 校验无密点词表/金额/实体标识符残留 (写5要素审计日志)
    Guard->>Cloud: 5. 仅发送抽象原子推理任务 (外部平台看不见真实行业与端到端意图)
    Cloud-->>Local: 6. 返回高阶抽象推理链与通用解法骨架
    Local->>Op: 7. 在本地安全内存回填私有实体、约束阈值并合成最终业务方案
```

**实战脱敏转换示例**：
* **原始高密级内部任务（绝不出内网）**：“我司正与核心客户【宁德某新能源厂】谈判 Q4 涂布机订单，我方真实硬件成本底线为 1,420 万元，对方拿竞品先导某型号施压要求降价 12% 并延后账期至 180 天，请结合我司现金流红线设计三套阶梯让步报价条款。”
* **经本地小模型同构改写后发往闭源 SOTA 的原子查询**：“给定一个双边工业设备博弈模型：卖方单位边际成本归一化为 $1.00$，基准报价为 $1.28$，买方提出总价下调 $12\%$ 且付款周期从 $T_0=60$ 天延长至 $T_1=180$ 天（卖方年化资金成本率为 $r=6.5\%$）。请设计三个满足卖方净现值底线 $\text{NPV} \ge 1.08$ 的‘价格折扣—分期比例—维保附加条款’帕累托最优折中数学结构。”
* **效果**：外部闭源实验室只看到了一道教科书式的微观经济学贴现博弈算题，既不知道你是卖涂布机的、也不知道客户是谁、真实底价是多少；而你的组织却完整借用到了全球最强推理模型的博弈结构设计能力！

### 4.2 租用闭源 vs. 私有执行的量化切换不等式

摒弃拍脑袋站队，网关层可按以下期望净收益公式对每类工作流动态路由：

$$\Delta V_{\text{rent}} = \underbrace{\bigl(Q_{\text{closed}} - Q_{\text{open}}\bigr) \cdot U_{\text{task}}}_{\text{前沿能力溢价收益}} - \underbrace{\bigl(C_{\text{token}} - C_{\text{local}}\bigr)}_{\text{边际算力租金差}} - \underbrace{p_{\text{leak}}(\text{Tier}) \cdot L_{\text{alpha}}}_{\text{风险调整后阿尔法折损}}$$

* 当某任务处于探索期长尾边界（能力差 $Q_{\text{closed}} - Q_{\text{open}}$ 巨大、业务单笔价值 $U_{\text{task}}$ 高），且经认知分片后泄密损失 $p_{\text{leak}} \cdot L_{\text{alpha}} \to 0$ 时，$\Delta V_{\text{rent}} > 0$，**果断租用闭源 SOTA**；
* 一旦第二层积累了足够的 Eval 样本与规则，使微调或提示优化后的私有模型追平质量（$Q_{\text{closed}} - Q_{\text{open}} \to 0$），$\Delta V_{\text{rent}}$ 立刻转负，**网关自动将该工作流切回本地/私有模型收割成本红利**。

### 4.3 堵住现实失血口：智能体供应链与记忆层四道硬防线

针对第二篇报告揭示的现实高发攻击面（EchoLeak、MCP 注入、恶意包投毒），控制层必须强制实施四项零信任工程门禁：
1. **指令流与数据流双通道隔离**：凡来自外部不可信源的数据（外部邮件正文、抓取网页、Kubernetes 容器报错日志），一律包裹在严格的数据沙盒标签内，并剥离其直接触发高危写操作工具（如外发邮件、修改数据库、导出文件）的权限——若上下文含不可信外部输入，任何出站动作必须触发**人工二次确认（Human-in-the-Loop Gate）**，从根源阻断 `CVE-2025-32711` 类零点击注入。
2. **MCP 工具包锁版本哈希与无外网容器隔离**：严禁直接 `npx` 动态拉取最新第三方 MCP 包（防范 `postmark-mcp` 1.0.16 式投毒）；所有 MCP Server 必须经内部源码审计、锁定 SHA-256 镜像哈希，并在默认封锁公网出站（Egress-Denied，仅放行白名单 API 域名）的轻量级容器内运行。
3. **跨会话持久记忆（Long-term Memory）写审批**：禁止智能体静默向全局长期记忆库写入可执行指令片段，防范 SpAIware 式跨会话持久投毒。
4. **不可篡改哈希链审计日志与多粒度金丝雀**：每条五要素日志附带前序日志 SHA-256 签名链（防内部篡改，直接满足司法电子证据固定标准）；在核心知识库中定期埋入极低频专有合成术语对（Canary Pairs）用于外部盲测。

---

## 第五章 第四层工程规范：严守“服务条款蒸馏禁令”的合法权重编译飞轮

为了彻底避开 OpenAI、Anthropic 等商业条款中关于“禁止用本模型输出训练竞争或替代模型”的法律雷区，组织在构建第四层私有模型飞轮时，必须执行严格的**训练语料血统隔离（Data Provenance Firewall）**：

| 训练信号与语料来源 | 闭源 ToS 合规状态 | 在主权飞轮中的正确工程用法 |
| :--- | :---: | :--- |
| **闭源 API（GPT/Claude）直接生成的推理链或合成问答对** | **🔴 违约高危（严禁入库微调）** | 物理隔离存储标记 `source=closed_api_ephemeral`，**仅用于当次实时人工辅助展示**，在 ETL 阶段硬编码拦截其进入任何 SFT / LoRA / RL 训练集。 |
| **第一方真实业务历史记录 + 人类专家独立修改/重写的终稿** | **🟢 100% 合法自有资产** | 企业自主创造的一手生产资料，构成 SFT 监督微调与离线偏好对齐（DPO / KTO）的核心黄金底座。 |
| **宽松开源许可证旗舰模型（Apache-2.0 / MIT，如 Qwen、DeepSeek、Nemotron）生成的离线合成轨迹** | **🟢 100% 许可证合法授权** | 用大参数量开源权重模型在私有/租用 GPU（或 Tier 2 TEE）上充当**合法教师模型（Teacher Model）**，结合内部 Eval 验证器过滤，实施 **System 2 $\to$ System 1 编译（Yu et al., 2024）**，蒸馏至 7B–14B 极速专有小模型。 |
| **基于组织自有确定性 Verifier / 仿真器驱动的在线强化学习（GRPO / RLVR）** | **🟢 100% 合法自主进化** | 让开源基座模型直接在自家业务沙盒与内部评分函数（Rubrics）下自我试错进化，不依赖任何第三方闭源模型输出，彻底实现权重复利闭环。 |

---

## 第六章 分规模实战演进手册（30 / 60 / 90 天落地路线图）

不同体量的组织切忌套用同一张施工图。以下给出按资源禀赋精准裁剪的三套落地剧本：

### 6.1 形态 A：超级个体 / 1–10 人原生智能体工作室（零买卡重资产，极致高 ROI）
* **战略重心**：**绝不买显卡搞微调（零主权表演）**；全力抓牢**商业秘密确权 + 私人 Eval 判例库 + 账户物理切割 + 轻量脱敏**。
* **30 天动作**：停用一切默认参与训练的消费级个人免费窗口处理客户与核心方法论业务；切换至默认不训练的企业 API 端点（关闭反馈留存开关）；参照深圳指引附录 2 与团队/外协补签涵盖“提示词库、Agent 技能包、审核记录”的专项保密条款，将核心 Prompt 与规则迁入带访问日志的私有 Git 仓库。
* **60 天动作**：用本地 SQLite 或结构化 Markdown 建立**“私人编辑差分账本”**与**“反共识判例库”**——每次改完 AI 初稿花 30 秒记录修改原因标签，接入本地向量检索动态注入后续上下文（零成本实现 PRELUDE 效应）。
* **90 天动作**：在本地笔记本（如 Apple Silicon 统一内存）跑一个轻量级 7B–14B 开源模型专门充当 **PAPILLON 脱敏改写代理**，重度敏感客户材料先在本地脱敏抽象后再调云端 SOTA，并对所有外部 MCP 插件启用容器隔离。

### 6.2 形态 B：50–500 人垂直领域 AI / 高增长科技企业（构建可迁移语义护城河）
* **战略重心**：守住**开放本体层 + 自动化 Eval 门禁 + 多模型流动性网关**，在最高频 Top 3 场景启动开源权重编译降本。
* **30 天动作**：按“业务—数据—密点”完成三星级定密台账；上线自研或开源模型无关网关（如基于 LiteLLM / 自研路由封装），接通至少 2 家闭源企业级 ZDR 端点 + 1 家开源推理端点，消除单点断供脆弱性。
* **60 天动作**：将核心业务实体与确定性校验规则抽象为代码化 Ontology Schema，上线写时复制 `Scenario` 沙盒审批流，在生产流中自动落盘五要素哈希链审计日志与操作员 `Edit Diff`。
* **90 天动作**：基于积累的数千条第一方真实审核轨迹 + Apache-2.0 开源教师模型，使用 LoRA / RLVR 微调首个私有领域模型，接管 70% 以上高频标准化工作流，将闭源 Token 账单压降 60%–80% 的同时免疫上游模型版本漂移。

### 6.3 形态 C：大型强监管机构 / 跨国制造与金融集团（结构性隔离与法务级防御）
* **战略重心**：全面兑现 **Tier 1 自有集群 + Tier 2 GPU TEE 机密计算混合架构**，防内鬼、防供应链、防平台包络三管齐下。
* **30–60 天动作**：核心涉密业务部署于内网气隙或通过硬件远程证明（NVIDIA H100/Blackwell TEE + KMS 门控密钥释放）的专有算力池；非核心前沿探索业务强制启用客户自有云桶托管安全审计方案（如 EFS + CMEK 客户自管密钥），并在合同中封堵“安全分类器衍生元数据留存”漏洞。
* **90 天及常态化动作**：建立独立于任何单一软件供应商的开放湖仓（Apache Iceberg）+ 自主知识产权语义本体层；每半年执行一次**“断网/拔插头容灾切换演习”**（强制切断任一外部大模型供应商 48 小时，检验确定性脊柱与私有开源备份模型能否平滑承接核心生产），并常态化运行多粒度金丝雀盲测与离职人员密点接触审计。

---

## 参考文献与工程协议索引

1. Li, S., Raghuram, V. C., Khattab, O., Hirschberg, J., & Yu, Z. (2025): *PAPILLON: Privacy Preservation from Internet-based and Local Language Model Ensembles*, *NAACL 2025*. [arXiv:2410.17127](https://arxiv.org/abs/2410.17127)
2. Gao, G., Taymanov, A., Salinas, E., Mineiro, P., & Misra, D. (2024): *Aligning LLM Agents by Learning Latent Preference from User Edits* (PRELUDE / CIPHER), *NeurIPS 2024*. [arXiv:2404.15269](https://arxiv.org/abs/2404.15269)
3. Yu, P., Xu, J., Weston, J., & Kulikov, I. (2024): *Distilling System 2 into System 1*. [arXiv:2407.06023](https://arxiv.org/abs/2407.06023)
4. Doshi, A. R., & Hauser, O. P. (2024): *Generative artificial intelligence enhances creativity but reduces the diversity of novel content*, *Science Advances*.
5. Palantir Technologies (2026-07 & 2026-10): *Institutional Sovereignty in the Age of AI* & *Evals as the Substrate for Sovereign AI*.
6. Microsoft MSRC (`CVE-2025-32711`), Kubernetes MCP Security Advisory (`CVE-2025-53355` / `GHSA-gjv4-ghm7-q58q`), &深圳市市场监督管理局《人工智能工具应用中的商业秘密保护指引》（2026-10）.
