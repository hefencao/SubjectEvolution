# SubjectEvolution

SubjectEvolution 是一个实验性模拟项目，用于在不预设奖励和人类社会语义的前提下，研究类似主体的内部组织如何出现、变化并产生因果影响。当前状态、活动任务与下一合法动作的唯一入口是 [`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md) 与 `state/` 下的五个 machine registries；本文只承载使命、方法论亮点、冻结成果索引与文档索引。

## 方法论要点

- **预注册与 stop-first**：每个实验先冻结停止条件、支持条件、协议与 target identity，再执行；正式结果不得回头换 seed、放宽 gate 或延长 horizon。
- **竞争解释强制**：任何失败先在 A 信号暴露 / B owner 缺失 / C 价值系统缺位 / D 选择压力不足 / E 任务不可辨识五类中定位，禁止机械调参续跑。
- **控制密集**：write-cut、port-cut、reciprocal recoding、permutation、availability reversal、feature-cut、zero-content 等因果对照是默认配置；独立 raw-only assessor 复核全部 gate。
- **探针隔离**：probe/oracle/select 只能验证能力之后的链路或作 observer，不得把正确答案写回正在被验证的主体路径。
- **状态优先治理**：机器可检查的 registry 拥有当前状态；Markdown 各自拥有唯一权威职责（见 [`docs/PROJECT_GOVERNANCE.md`](docs/PROJECT_GOVERNANCE.md) 的权威矩阵）。

## 关键成果索引（均为有界结论）

以下只列方向与边界；精确数字与资格细节只在 [`docs/results/`](docs/results/) 与 `state/capability_registry.json`。

- **选择来源价值闭合物理归因**：SG-57 以全最终群体 hereditary resource0 符号组合闭合 SG-44 的物理 ThoughtEvent 归因接口（formal qualified，bounded）。
- **学习价值到行为闭环**：PRED-SV0..SV4 把学习到的候选后果经选择来源价值、图内候选解释与既有 Action 路由推到采样显化与客观 custody/物资保有差（study 组合，逐级 bounded）。
- **中性预测所有权**：PRED-P1/G0/BIND-G0/ERR-I0/CF0/CI0/CR0/AR0 建立固定拓扑下的客观后果预测、零样本 held-out 特征泛化、跨 recoding Action-effect 迁移、预测误差图内消费与采样前候选投影/解释链（component/route 级 bounded）。
- **ThoughtEvent 底物**：T1 起建立统一事件、可演化 recall 结构、表型敏感成本、物理能量耦合与真实周转的完整机制与负面/边界台账；CTX0/RBW0/LRQ0/PFE0/FEI0/QE0/QC0/MS0/MR0/IT0 提供 fact 寻址召回、多坐标读取、latent 查询、历史证据回挂与有界认知微调度。
- **过程信用与 Goal 样再入**：PRED-PC0 精确 cognition-identity 过程信用传输 × PRED-GOAL-PC1 有界 Goal-like re-entry 组合已支持；自然 Goal 语义、Teacher 权威与通用价值仍未资格。
- **知识传播与泛化对照**：KNOW-CONTROL-01 证明 legacy KnowledgeSystem 可零直接样本传播局部后果并因果改变 Action；GEN-CONTROL-01 在 held-out 特征组合分离出因子化泛化效应（study-local 对照路线）。
- **实体神经认知主线**：SUBJECT-NN-R0 冻结 X/Y→A→B 生产验收锚点；R1 交付有序认知操作载体与固定预算调度器；R2 交付有界实体/关系 working set 与中立 partner-fact ingress（default-off component）。完整求解链与深链压缩尚未声称。

## 边界

**主体路径硬门**

- Objective-Fact 只是事实；不得向被验证的主体路径注入 designer reward/value、正确实体/Action/Goal 标签或 oracle 答案；
- 探针/oracle/select 只能作 observer 或验证 select 之后的链路；
- 正式 target 冻结后不得回头换 seed、放宽 gate 或延长 horizon；
- `TOPO-T0` hard-blocked，解锁判据见 [`docs/SCIENTIFIC_ISSUES.md`](docs/SCIENTIFIC_ISSUES.md)。

**允许的中间件**

- 固定 sign/value fixture 与受控图内价值解释可用于组件验证（SG-14 diagnostic 臂、PRED-ERR-I0/PRED-CI0），资格化"价值已给定后"的 downstream 能力；
- manual/task teacher 可作训练期过程信用中间件（PRED-PC0）；knowledge/social/self 来源在可靠性资格前 evidence-only；
- bootstrap readout 作为显式标记的架构 baseline。

**催化不足时的引导**

- 若催化选择难以筛出某类结构（如 Goal 样 token 再入），可在最少预设下引导生成或引入显式标记的网络偏置/bootstrap 先验，逐切片走 mechanism-admission review；`goal_satisfied` 类答案标签仍不得进入主体路径。

## 候选研究方向

基于已资格 substrate 的可能分支，各需独立准入（规则见 [`docs/PROJECT_GOVERNANCE.md`](docs/PROJECT_GOVERNANCE.md) §4.8）：

- **价值形态**：resource0 符号之外的上下文条件/多坐标价值载体；
- **知识与语言结构**：exact-context 传播之上的可组合/指称结构；
- **注意力机制**：token/端口选择偏置的可演化底物（T9 recall 结构 × RBW0 多坐标带宽）；
- **神经表示迁移**：BIND-G0 binding-transfer 向多坐标/实体条件的推广。

## 文档索引

- 项目宪章：[`docs/PROJECT_CHARTER.md`](docs/PROJECT_CHARTER.md)
- 项目治理：[`docs/PROJECT_GOVERNANCE.md`](docs/PROJECT_GOVERNANCE.md)
- 当前架构：[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- 类型化任务树：[`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md)
- 当前科学问题：[`docs/SCIENTIFIC_ISSUES.md`](docs/SCIENTIFIC_ISSUES.md)
- 长期对齐 owner：[`docs/alignment/`](docs/alignment/README.md)
- Stage 3C 冻结结果：[`docs/results/SUBJECT_VM_STAGE3C_RESULTS.md`](docs/results/SUBJECT_VM_STAGE3C_RESULTS.md)
- ThoughtEvent 冻结结果：[`docs/results/THOUGHT_EVENT_RESULTS.md`](docs/results/THOUGHT_EVENT_RESULTS.md)
- Subject Graph VM 合同：[`docs/PARTITIONED_SUBJECT_GRAPH_VM.md`](docs/PARTITIONED_SUBJECT_GRAPH_VM.md)
- ThoughtEvent、思维链与语言研究合同：[`docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`](docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md)
- 版本变更记录：[`docs/CHANGELOG.md`](docs/CHANGELOG.md)
- 仓库代理规则：[`AGENTS.md`](AGENTS.md)
- 探索晋升与分级验证：[`docs/WORKFLOW_PROFILES.md`](docs/WORKFLOW_PROFILES.md)
- 测试分层合同：[`docs/TESTING.md`](docs/TESTING.md)
