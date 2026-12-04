# 主权 AI 与组织阿尔法：闭源模型会吸收你的竞争优势吗

本报告检验一个假说：组织使用闭源 AI 与智能体时，其创新性阿尔法会被模型提供方吸收，转化为竞争关系，最终消融组织自身的优势。研究截止 2026 年 11 月 13 日，方法为原话核验、条款比对、论文与执法案例交叉验证。一手来源存档于同级 sources/ 目录，关键引文均经原文核对。

# 第一章 问题的提出：一个需要检验的假说

## 一、假说的内容

组织在引入闭源大模型与智能体时，会把自己最值钱的东西持续喂给外部模型：专有流程、提示词工程、审查规则、决策经验。假说认为，这些组织阿尔法会被提供方吸收进权重，再经由模型更新、蒸馏或其他客户的使用，回流为竞争对手的能力，最终消融组织自身的差异化优势。Palantir CEO Alex Karp 的公开言论让这一担忧进入主流视野，他宣称客户应当控制自己的算力、模型、数据栈和阿尔法。

这个假说值得严肃检验，因为它同时踩中两个直觉：数据是资产，平台会吞噬互补者。但直觉不等于机制。本报告把假说拆成三个可分别验证的子命题。其一，输入是否进入训练，这是技术路径。其二，提供方是否有激励与能力把客户知识转化为竞争武器，这是经济路径。其三，即便前两者不成立，竞争优势是否仍会以其他方式被稀释，这是替代路径。三条路径的证据强度差异极大，混在一起谈，是这场讨论失焦的根源。

## 二、证据分级与事实校准

本报告区分四层证据：Karp 本人署名或具名原话；Palantir 公司白皮书，无 Karp 署名，属公司论述且与商业利益相关；独立学术研究、厂商官方条款与监管文件；执法案例。凡未在一手来源核到的说法，一律标注为未证实。核心校准结果如下表。

| 说法 | 来源 | 核验结果 |
| --- | --- | --- |
| Karp 称客户应控制 their alpha | CNBC 2026-07-01 专访 | 属实，原文可查 |
| 主权 AI 由 Karp 首创 | NVIDIA 官方博客 | 不成立，黄仁勋 2023 年已公开倡导 |
| 闭源厂商默认用企业 API 数据训练 | 各厂商官方文档 | 不成立，主流企业接口默认不训练 |
| 模型能逐字吐出训练数据 | USENIX 2021 与 2023 论文 | 属实，但对象是训练数据而非客户输入 |
| 提示词模板可构成商业秘密 | 央视网 2026-08-20 | 属实，杭州孙某案 |
| 提供方已系统性吸收客户知识产权 | Palantir 白皮书 | 未证实，白皮书仅论证激励结构 |

# 第二章 Karp 的主权 AI：原话、谱系与商业语境

## 一、两条谱系：国家主权与机构主权

问题在于，主权 AI 并非 Karp 首创。黄仁勋 2023 年 11 月 17 日在 Scaleway ai-PULSE 炉边谈话中提出，每个地区、每个国家都需要建设自己的主权 AI。NVIDIA 官方定义强调本国基础设施、本地数据与本土人才三要素。这是国家层面的谱系，动机是技术自主与供应链安全。

Karp 的用法不同。2026 年 5 月 13 日接受 [POLITICO 与 BILD 采访](https://www.politico.eu/article/palantir-ceo-alex-karp-germany-military-software-contracts/)时，他以乌克兰使用 Palantir 软件为例说：“We have no access. In that sense, in my view, there's no sovereignty issue.”他无法阻止乌克兰使用系统，“They control that.”主权在他这里指运营控制权：谁能访问、谁能修改、谁能决定用途，与供应商国籍无关。一家外国公司照样可以交付主权，只要控制权留在客户手里。这个区分是理解后续所有论证的钥匙：主权不是采购国产替代，而是控制权的归属。

## 二、原话逐条核验

2026 年 6 月 29 日的[联合新闻稿](https://investors.palantir.com/news-details/2026/Palantir-Launches-Engine-for-Deploying-NVIDIA-Nemotron-Open-Models-in-Sovereign-Environments/)里，Karp 给出关键表述：合作要消除专有洞察迁入闭源模型权重的安全风险与合理担忧。这是吸收论最接近 Karp 本人的表述。次日，Palantir 官方 X 账号发布[九点 AI 主权宣言](https://x.com/PalantirTech/status/2074571361809530897)，批评“tokenmaxxing”（堆 token 用量）商业模式，要求企业保持数据所有权。

7 月 1 日的 [CNBC 专访](https://www.cnbc.com/2026/07/01/palantir-karp-open-ai-anthropic-tokens.html)里，Karp 把问题说得更完整。他说自己与 NVIDIA 的一致之处，在于客户想要的控制权：“control over their compute, their models, their data stack and their alpha.”紧接着是被反复引用的那句：“They want to know they own the means of production.”他们要确认自己拥有生产资料，而不是把它转移给别人。他批评按 token 计费的模式：“something has gone completely wrong.”

2026 年 11 月 2 日的 [Q3 股东信](https://www.palantir.com/q3-2026-letter/en/)里，Karp 把问题推向更尖锐的版本：“We have no interest in building software that leeches the value and alpha from our partners.”他把真正的对齐问题定义为科技公司利益与客户利益的对齐，而非模型目标与人类目标的对齐。同一封信却写道：“It is our firm and unwavering intent to take the entire market, the whole thing.”保护客户阿尔法与夺取整个市场，在同一份文件里并存。

## 三、商业语境：论证者卖什么

Palantir 卖的是控制权：AIP、Ontology、Foundry、Apollo 平台，以及与 NVIDIA 合作的 Nemotron 开放模型部署引擎。主权叙事恰好把它与按 token 收费的 OpenAI、Anthropic 区分开。前者卖控制权与基础设施，后者卖推理用量。指出利益相关是校准，不是否定。但读者应当知道，闭源吸收阿尔法的论述出自一家靠帮你对抗闭源赚钱的公司。两份白皮书均无 Karp 署名，属于公司论述，引用时应与 Karp 个人原话分开计价。

# 第三章 Palantir 的阿尔法迁移论证

## 一、结构性激励论

2026 年 7 月，Palantir 发布[《Institutional Sovereignty in the Age of AI》](https://assets.ctfassets.net/xrfr7uokpv1b/yF0AXklHQd7K3SqKICNTM/e9f9167d1b3c7cce56ab3b8c4cc572da/Palantir_-_Institutional_Sovereignty_in_the_Age_of_AI.pdf)白皮书，核心命题是：模型提供方有结构性激励，把尽可能多的企业智能迁入自己的权重。白皮书列出四种后果：把你的洞察租给你的竞争对手；最大化你的 token 消耗；在你高利润的工作流上寻租；或者干脆取代你。

白皮书的关键限定是：“Even if AI model providers do not yet have a plan to commoditize the tribal knowledge of your business into the weights of their models, they have a growing incentive to do so.”即便提供方尚无计划，激励也在增长。这是关于激励结构的论证，不是关于已发生行为的指控。白皮书据此定义“易被提取模型”（Extraction-Prone Models）：由存在竞争激励的第三方训练、且无零数据保留保障的模型。判断标准是结构位置，不是厂商承诺。

## 二、阿尔法存放在哪里

2026 年 10 月，姊妹篇[《Evals as the Substrate for Sovereign AI》](https://www.palantir.com/assets/xrfr7uokpv1b/4mztHRLrQU3T5CoNpX7QUH/3e1ecde0ca3344937b813e55e8ea118b/Evals_as_the_Substrate_for_Sovereign_AI.pdf)回答了一个问题：阿尔法存放在哪里？白皮书的判断是：“This is why evals are a source of institutional alpha. Models and model capabilities are also available to your competitors.”模型能力人人可买，评估体系才是机构专属：什么算好、什么可接受、你的偏好与结果标准。

白皮书把主权资产分为四层，排序如下表。

| 资产层 | 内容 | 便携性 |
| --- | --- | --- |
| Ontology | 业务对象、关系与约束 | 换模型后存活 |
| Evals | 偏好、验收标准与结果定义 | 机构专属 |
| Procedural Layer | 流程与操作规则 | 可导出复用 |
| 权重 | 后训练参数 | 最不便携 |

白皮书对权重位置的判断是：“Post-trained weights are not the most portable form of your alpha.”后训练权重反而不是最便携的阿尔法形态，写进 Ontology 的约束能在换模型、换供应商后存活。HD Hyundai Oilbank 的采购安全系统提供了具体场景：操作员对模型输出的每一次编辑差异，被白皮书称为系统里最接近梯度的东西，它是反馈飞轮的燃料。但并非每次纠正都该变成规则，临时维护与永久知识要区分。机构必须拥有这个飞轮，而不是把飞轮交给模型提供方。

## 三、两种访问模式与保障阶梯

白皮书把选择压缩为两种访问模式。A 租用：闭源 API，保护来自合同。B 拥有：开放权重，保护来自结构。配套 S0 到 S9 的保障阶梯，把主权从口号变成可分级验收的工程指标。[产品页](https://www.palantir.com/sovereignaios-modelengine/)列出十条架构强制准则，包括显式数据授权、安全边界、客户间架构级隔离、数据可携带。其余准则还有禁止竞争性复制、被遗忘权、完整可审计、基础模型防火墙等。数据可携带的要求是开放、非专有格式，没有锁定。

蒸馏禁令是一个容易被忽略的问题。闭源模型服务条款普遍禁止用输出训练竞争模型。白皮书指出：这意味着你连把自身使用经验合法转化为自有权重的权利都没有。开放权重的价值不只是便宜，而是解除了这把法律锁。

## 四、白皮书自己承认什么

诚实的引用必须包含让步。白皮书承认：“US frontier models are materially more capable than open-source models today. That gap is narrowing, but it is unlikely to ever close.”美国前沿模型今天明显更强，差距在缩小但可能永不消失。它也承认，数据不被他人查看等保护在多数企业合同中名义上已经成立，问题在措辞疏松与诉讼取证风险。审计一章更直言：提供方永远不会告诉你，你的数据如何影响了权重。展示推理 token 只是“可解释性表演”（explainability theater）。防御性审计是不完美的，但缺少审计，你连提起数据挪用诉讼的因果证据都没有。

# 第四章 技术机制：知识如何流入权重

## 一、推理不等于训练

假说的第一个问题是技术路径：调用 API 是推理，权重不更新。训练是另一条需要刻意启动的管道。主流企业接口默认不用客户数据训练：OpenAI API 默认不训练，Anthropic 商业条款默认不训练，Azure OpenAI 明确数据不提供给 OpenAI。Palantir 自己的 AIP 架构文档也承诺，经其平台调用的 GPT、Gemini、Claude、Grok，都不使用传输数据再训练。输入即入权重的直觉，在企业级合同与技术默认值下是被阻断的。吸收要成立，必须绕道：消费级工具、反馈例外、日志访问、泄露，或未来政策变更。

## 二、记忆与提取：已证实的边界

训练数据进入权重后的问题在于：它确实可能被吐出来。Carlini 等人在 USENIX Security 2021 论文中，从 GPT-2 提取出 604 条唯一逐字记忆样本，占 1,800 个候选的 33.5%。样本包括 32 条联系方式、46 个具名个人、随机 UUID 与有效 URL。Nasr、Carlini 等人 2023 年的后续研究用约 200 美元查询，对 gpt-3.5-turbo 实施“偏离攻击”，诱导模型无限重复单一词元，提取出超过一万条唯一逐字记忆样本。

边界同样清楚：这些研究提取的是训练数据，且主要通过与公开语料匹配验证。它们不是提取其他客户聊天记录的证明，也不能外推为 2026 年模型的当前漏洞。它们证明的是一个条件命题：凡进入训练之物，原则上可被提取。所以真正的问题不是模型会不会吐，而是什么进入了训练。

## 三、保留政策的灰色地带

保留政策的问题在于：不训练不等于不保留。三类保留要分开看。滥用监控日志：OpenAI 默认 30 天，Azure 可申请豁免，Google 企业接口 90 天。应用状态：OpenAI 存储至删除为止，Google Deep Research 保留 7 天，搜索接地保留 3 天。反馈例外：Anthropic 用户提交反馈时，整个对话可保留至多 5 年，管理员可禁用。Google 消费级产品默认开启训练，除非手动退出。保留的数据可被传票调取、可被泄露、可因政策变更而改变用途。零数据保留（ZDR）能消除保留，但通常需要审批且牺牲部分功能。合同保护的真实强度，取决于这些例外条款而非首页承诺。

## 四、更现实的泄露面：智能体攻击链

对智能体组织而言，真实场景里的泄露路径大多不经过权重。EchoLeak（CVE-2025-32711）针对 M365 Copilot，是零点击间接提示注入漏洞，攻击者借邮件内容外泄数据，微软标注未被在野利用且已修复。Kubernetes MCP 漏洞（CVE-2025-53355）借 Pod 日志注入，诱导智能体构造恶意工具参数。SpAIware 演示了向 ChatGPT macOS 客户端持久记忆注入指令，长期外泄对话数据。postmark-mcp 恶意包在 15 个正常版本建立信任后，于 1.0.16 版开始密送用户邮件。这些是攻击面问题：工具、记忆、供应链。加上人的因素，杭州孙某案里，阿尔法是经由离职员工发给配偶公司的，不是经由权重。智能体把组织知识暴露给一条比厂商训练短得多的攻击链。

# 第五章 厂商条款与保留政策比较

## 一、政策矩阵

下表汇总截至研究截止日各厂商官方文档的关键差异，来源见参考文献。消费级与企业级是两套世界，混用是多数误判的来源。

| 厂商与场景 | 默认训练 | 保留与例外 |
| --- | --- | --- |
| OpenAI API | 否 | 滥用日志 30 天；状态存至删除；ZDR 需审批 |
| ChatGPT 消费级 | 默认参与改进 | 可在数据控制中关闭 |
| Anthropic 商业与 API | 否 | 反馈触发整段对话保留至多 5 年 |
| Google Gemini 消费级 | 默认开启 | 需手动关闭；活动记录可设自动删除 |
| Google 企业接口 | 否 | 滥用监控 90 天；接地数据 3 至 7 天 |
| Azure OpenAI | 否 | 数据不提供给 OpenAI；监控可申请豁免 |
| Palantir AIP | 否 | 承诺不用传输数据再训练第三方模型 |

## 二、蒸馏禁令与中间层

蒸馏禁令的问题在于双向性：OpenAI 服务协议与 Anthropic 商业条款都限制用输出构建竞争模型。它保护提供方的阿尔法，同时锁住客户把使用经验转化为自有权重的通道。中间层提供了一条折中路。Palantir AIP 这类平台用合同与架构把闭源模型包起来，承诺不回流、可审计、可携带。主权因此不必是全有或全无，可以在租用模式上叠加结构性保障，但保障的上限仍由底层条款决定。

# 第六章 经济机制：优势如何被稀释

## 一、组织内部的技能收敛

Brynjolfsson、Li 与 Raymond 的《Generative AI at Work》发表于 QJE 2025，研究覆盖 5,172 名客服坐席：生成式 AI 使生产率提高 15%，新手提升约 30%。机制是工具把高绩效者的隐性知识扩散给低绩效者。这对假说的启示是双向的：知识确实会顺着工具流动，但流动首先发生在组织内部。被压缩的是内部技能差，而非跨企业泄露。若你的优势依赖少数人的隐性经验，工具本身就在稀释它，与厂商是否训练无关。

## 二、平台进入互补者市场

Zhu 与 Liu 的亚马逊研究记录平台进入第三方卖家产品空间的行为。平台利用聚合数据识别成功产品，进入约 3% 的互补者品类，且偏向成功者。这是平台吞噬互补者的最扎实证据，但它是电商证据，不是 AI 证据。类比到模型提供方：它们同样看得见哪些工作流最值钱，进入高价值垂直领域的激励真实存在。但进入成本、监管与能力边界不同，3% 不能直接搬用。

## 三、数据价值与扩散不均

Klein 等人 2025 年与搜索引擎 Cliqz 合作的实验固定算法，只改变历史查询数据量。小引擎在常见查询上已能逼近 Google 质量，差距集中在占流量 74% 的稀有查询。更多数据明显改善稀有查询结果。数据是优势，但优势集中在长尾。对组织而言，你的稀有查询正是专有场景与边缘案例，也就是评估体系覆盖的部分。Babina 等人的研究则显示 AI 采用集中于大企业，AI 密集企业增长更快。扩散未必拉平差距，可能扩大差距。若吸收机制成立，受益最大的恰是数据规模更大的玩家。

## 四、价值攫取不等于阿尔法吸收

Karp 对 token 计费的批评指向另一种稀释：按用量收费让提供方在你高利润工作流上持续抽成，无需拿走你的阿尔法。这是价值分配问题，不是知识转移问题。把两者混为一谈，会高估吸收的解释力，低估商业模式本身的议价权含义。

# 第七章 中国视角：法规、指引与第一案

## 一、暂行办法的适用边界

《生成式人工智能服务管理暂行办法》2023 年 8 月 15 日施行。第二条把适用范围限定为向境内公众提供服务，企业内部研发与自用智能体不在其直接射程内。这是讨论中国合规时最常被忽略的边界。第四条要求保护商业秘密。第十一条要求提供者不得非法留存能够识别使用者身份的输入信息和使用记录，不得非法向他人提供。对公众服务的提供者，输入保密已是法定义务，而非可选承诺。

## 二、深圳指引：把密点映射进 AI 场景

深圳市市场监管局在 2026 年 10 月 30 日发布一份指引，题为《人工智能工具应用中的商业秘密保护指引》。成文于 10 月 29 日，属指导性文件，不具行政强制力。它的方法论值得注意：按业务—数据—密点逐层映射，把技术方案、客户数据细化为独立密点。每个密点要明确载体：代码仓库路径、数据表、提示词模板、训练日志。密级分核心、重要、普通三级。核心与重要商秘严禁输入任何公有消费级 AI 工具。普通商秘经脱敏与审批后，方可输入企业级或私有化部署工具。配套措施包括负面清单、采购尽调、白名单与退出管理。这是地方监管第一次把商业秘密管理体系完整映射到 AI 工具场景。

## 三、孙某案：提示词成为商业秘密

央视网 2026 年 8 月 20 日报道市场监管总局六起典型案例，其中杭州孙某案是全国首例 AI 垂类大模型商业秘密案。孙某 2011 年入职杭州某 AI 企业任资深算法专家，2023 年 12 月以配偶名义注册法原（杭州）科技有限公司。2024 年 6 月，他向法原研发人员发送权利人的专属提示词模板、审查规则、标注规范。专家论证认定该组合具备非公知性、商业价值与保密管控要件，构成 AI 垂直领域新型集成式技术商业秘密。2026 年 5 月 28 日，杭州市场监管局责令停止泄密并罚款 35 万元，法原另案处理。

案件突破在于破除“代码情结”：自然语言集成方案与非标运营规则可独立构成商业秘密。对超级个体来说，这一点很重要：你的提示词库与工作流规则，只要采取保密措施，就是受法律保护的经营资产。而本案的泄露路径是离职员工，再次印证：阿尔法流失的第一风险是人，不是权重。

# 第八章 反方论证与对立张力

## 一、能力差：主权的代价

白皮书自己承认的问题：前沿闭源模型明显更强，且差距可能永不消失。对最难的推理任务，租用前沿能力本身就是阿尔法来源。此时选择主权等于选择降级。理性的决策是按工作流切分：多数任务不需要前沿智能，微调后的开放模型可以越级完成任务。少数任务值得为能力付出租金。主权是组合问题，不是站队问题。

## 二、合同保护可能已经足够

合同保护的问题在于是否足够：企业级默认不训练、ZDR、审计权、删除权叠加之后，输入进权重的直接路径在当下基本被封死。吸收叙事若被表述为正在发生的事，证据并不支持。它最强的形态是激励结构使未来风险不可忽视。两者政策含义不同：前者要求立即撤离，后者要求分级保障与持续审计。把后者当前者，是这场讨论里最常见的偷换。

## 三、阿尔法在执行中，不在数据里

即便数据泄露，竞争者仍需 Ontology、流程、分发、信任与迭代速度才能复制能力。Cliqz 实验的另一面是：小引擎没有 Google 的数据也能在常见查询上逼近它。数据优势集中于长尾，而非全量。但反方的反方同样成立：评估体系与决策轨迹恰恰降低了长尾复制的门槛，白皮书说的飞轮正是这部分。数据不等于能力，但数据加速度。

## 四、开放权重不等于主权

白皮书的要求很明确：Ownership must be practical, not merely nominal. 所有权必须可检验、可导出、可修改、可治理。多数组织没有后训练与评估运维能力，下载权重只是主权表演。S0 到 S9 阶梯的存在本身就说明：主权是程度问题，需要工程投入兑现。对超级个体，这一条更为冷峻：你可能买得起权重，买不起运维。

## 五、什么证据能推翻吸收假说

可操作的证伪条件包括：在外部模型中触发只有你提供过的金丝雀事实；诉讼取证发现客户数据进入训练管道；独立审计证实跨客户污染。白皮书也承认审计的极限：提供方从数千客户聚合数据时，单一客户的贡献可能根本无法检测。它们永远不会公开权重受影响的方式。一个原则上不可外部证伪的风险，其治理只能靠结构：不保留、不共享、可退出，而非信任。这既是假说的弱点，也是它作为治理议题的韧性所在。

# 第九章 治理工具链：从企业到超级个体

## 一、企业治理操作清单

以下步骤综合白皮书、深圳指引与厂商条款，按落地顺序排列。

1. 密点盘点：按业务—数据—密点映射，为每个密点指定载体与密级，提示词模板与训练日志一并纳入。
2. 分级接入：核心与重要商秘只进私有化或开放权重环境；普通商秘走企业接口并争取 ZDR；消费级工具只处理公开信息。
3. 合同加固：写明不训练、保留上限、审计权、删除权与数据可携带格式，警惕反馈与滥用监控例外。
4. 全链路审计：按发起者、输入、模型、访问数据、输出动作五要素留存只增不改的日志，这是未来维权的因果证据。
5. 金丝雀验证：向模型注入只有你知道的虚构事实，定期在外部模型中检测是否复现。
6. 评估资产化：把操作员纠正与验收标准沉淀为可导出、可版本化的评估体系，让飞轮留在自己手里。
7. 退出预案：定期演练数据与评估导出，确认换模型、换供应商时约束仍然存活。

## 二、超级个体：把提示词库当资产

孙某案确认了提示词模板的商业秘密地位，前提是保密措施。个人创作者可以照搬分级逻辑：公开内容用消费级工具提效。核心方法论、私有提示词库与客户数据，只进本地或开放权重环境，或至少使用不训练的企业接口。比工具选择更重要的是保留自己的反馈飞轮：记录哪些纠正让输出变好，形成私人评估集。这是模型换代时唯一带得走的东西。智能体记忆层与第三方 MCP 工具是新的暴露面，安装前按供应链对待。

## 三、审计与金丝雀的限度

五要素日志的价值在法律层面：白皮书指出，数据挪用诉讼要求你喂给模型的数据是可审计的，否则因果链无从建立。金丝雀是少数能主动检测吸收的手段，但聚合效应使其灵敏度有限，SOC 2 报告也不覆盖训练管道。审计不能证明清白，只能提高背叛的成本与可发现性。这恰是制度设计而非技术幻想的定位。

# 第十章 结论与讨论议程

## 一、对原假说的回答

对原假说的回答是：部分成立，但机制与直觉不同。闭源 API 输入到提供方权重再到竞争对手的直接路径，在当前主流企业合同与技术默认值下未被证实，且被多重机制阻断。已被证实的阿尔法流失路径，是人的泄露、智能体攻击链与消费级误用。结构性激励论证有力，但属于未来风险，白皮书并未给出已发生吸收的证据。竞争优势确实在被稀释，经由内部技能收敛、按用量抽成与平台进入激励，这些都不需要权重被触碰。主权因此不是用不用闭源的站队，而是控制权归属的分级工程：谁能访问、谁能修改、谁能带走、谁能审计。Karp 的论述值得听取，但应当按商业论述校准后使用。他的对手与他的客户，面对的是同一组条款。

## 二、后续讨论问题清单

1. 你的阿尔法实际存放在哪一层——数据、流程、评估、关系还是迭代速度？哪一层最容易被复制？
2. 当某个工作流的能力差大于泄露风险时，你接受租用吗？切换阈值如何量化？
3. 超级个体负担得起结构性主权吗，还是合同性主权（不训练加审计）已是性价比最优？
4. 智能体记忆层与工具供应链，是否比权重更值得优先设防？
5. 什么证据会让你改变立场——金丝雀复现、诉讼取证，还是厂商政策变更？
6. 如果权重黑箱永不开放，可审计的主权最终是法律问题还是技术问题？责任应如何在厂商、集成商与使用者之间分配？

## 参考文献

[1] Palantir 公司白皮书：《Institutional Sovereignty in the Age of AI》（2026 年 7 月）。[PDF 原文](https://assets.ctfassets.net/xrfr7uokpv1b/yF0AXklHQd7K3SqKICNTM/e9f9167d1b3c7cce56ab3b8c4cc572da/Palantir_-_Institutional_Sovereignty_in_the_Age_of_AI.pdf)

[2] Palantir 公司白皮书《Evals as the Substrate for Sovereign AI》（2026 年 10 月）。[PDF 原文](https://www.palantir.com/assets/xrfr7uokpv1b/4mztHRLrQU3T5CoNpX7QUH/3e1ecde0ca3344937b813e55e8ea118b/Evals_as_the_Substrate_for_Sovereign_AI.pdf)

[3] Palantir 与 NVIDIA 联合新闻稿（2026-06-29），Karp 与黄仁勋具名引语。[公告原文](https://investors.palantir.com/news-details/2026/Palantir-Launches-Engine-for-Deploying-NVIDIA-Nemotron-Open-Models-in-Sovereign-Environments/)

[4] CNBC 专访报道（2026-07-01），Karp 阿尔法原话出处。[报道原文](https://www.cnbc.com/2026/07/01/palantir-karp-open-ai-anthropic-tokens.html)

[5] Palantir Q3 2026 股东信（2026-11-02，Karp 署名），leeches alpha 与市场宣言出处。[股东信原文](https://www.palantir.com/q3-2026-letter/en/)

[6] POLITICO 欧洲版报道（2026-05-13），Karp 谈乌克兰与主权控制权。[报道原文](https://www.politico.eu/article/palantir-ceo-alex-karp-germany-military-software-contracts/)

[7] Palantir 官方 X 九点主权宣言（2026-06-30）。[原帖](https://x.com/PalantirTech/status/2074571361809530897)

[8] Palantir 开放模型引擎产品页，十条架构强制准则。[产品页](https://www.palantir.com/sovereignaios-modelengine/)

[9] NVIDIA 博客 What Is Sovereign AI 与 Scaleway 炉边谈话（2023-11-17），国家主权谱系。[定义篇](https://blogs.nvidia.com/blog/what-is-sovereign-ai/)与[谈话实录](https://blogs.nvidia.com/blog/fireside-chat-scaleway/)

[10] Carlini 等：《Extracting Training Data from Large Language Models》，USENIX Security 2021，604 条记忆样本。[论文 PDF](https://www.usenix.org/system/files/sec21-carlini-extracting.pdf)

[11] Nasr、Carlini 等：《Scalable Extraction of Training Data from (Production) Language Models》，2023，偏离攻击与逾万条样本。[论文页](https://arxiv.org/abs/2311.17035)

[12] OpenAI API 数据使用指南，默认不训练与保留政策。[官方文档](https://developers.openai.com/api/docs/guides/your-data)

[13] OpenAI 帮助中心 Data controls in ChatGPT，消费级数据控制。[帮助文档](https://help.openai.com/en/articles/7730893-data-controls-in-chatgpt)

[14] Anthropic 商业条款与训练 FAQ，默认不训练及反馈例外。[商业条款](https://www.anthropic.com/legal/commercial-terms)与[训练 FAQ](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training)

[15] Google Gemini 企业 FAQ 与滥用监控文档，保留期限。[企业 FAQ](https://cloud.google.com/gemini-enterprise/faq)与[监控文档](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/abuse-monitoring)

[16] 微软 Azure OpenAI 数据隐私文档，数据不提供给 OpenAI。[官方文档](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy)

[17] Palantir AIP 架构文档，第三方模型不再训练承诺。[架构文档](https://palantir.com/docs/foundry/architecture-center/aip-architecture/)

[18] Brynjolfsson、Li、Raymond《Generative AI at Work》，QJE 2025, 140(2):889–942。[期刊页](https://academic.oup.com/qje/article/140/2/889/7990658)

[19] Zhu、Liu《Competing with Complementors》，亚马逊平台进入研究。[工作论文](https://www.hbs.edu/ris/Publication%20Files/amazon_2018-06-05_4a83c515-af0c-4366-9fba-8fb059d0b4f6.pdf)

[20] Klein、Kurmangaliyeva、Prüfer、Prüfer《How important are user-generated data for search result quality?》（2025-01-14），Cliqz 实验。[论文 PDF](https://prufer.net/wp-content/uploads/2025/01/search-result-quality_final.pdf)

[21] Babina 等：《Artificial Intelligence, Firm Growth, and Product Innovation》，NBER w31325。[工作论文](https://www.nber.org/system/files/working_papers/w31325/w31325.pdf)

[22] 微软 MSRC CVE-2025-32711（EchoLeak）通告。[漏洞通告](https://api.msrc.microsoft.com/sug/v2.0/en-US/vulnerability/CVE-2025-32711)

[23] MCP 工具链注入漏洞 GHSA-gjv4-ghm7-q58q（CVE-2025-53355）。[漏洞记录](https://osv.dev/vulnerability/GHSA-gjv4-ghm7-q58q)

[24] Embrace The Red 博客 SpAIware，ChatGPT macOS 持久记忆外泄演示（2024）。[演示原文](https://embracethered.com/blog/posts/2024/chatgpt-macos-app-persistent-data-exfiltration/)

[25] Postmark 官方关于恶意 postmark-mcp 包的声明。[官方声明](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package)

[26] 国家网信办《生成式人工智能服务管理暂行办法》（2023-08-15 施行）。[办法原文](https://www.cac.gov.cn/2023-07/13/c_1690898326863363.htm)

[27] 深圳市市场监管局《人工智能工具应用中的商业秘密保护指引》（2026-10-30）。[发布页](https://amr.sz.gov.cn/gkmlpt/content/13/13047/post_13047555.html)

[28] 央视网《市场监管总局公布六起侵犯商业秘密典型案例》（2026-08-20），孙某案全文。[报道原文](https://news.cctv.com/2026/08/20/ARTI52mGq5uLIxeLFOBIFlFy260820.shtml)

## 后记

核验说明：本报告全部引文已对照一手来源核对，原文存档于 sources/ 目录，读者可以按参考文献逐条复查。后续讨论建议从第十章问题清单切入：先定位你的阿尔法存放在哪一层，再决定为它配置哪种主权。若需要把某一章展开为独立分析，可以在本次研究的基础上继续。