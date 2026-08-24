# 多来源过程评价与逐认知信用对齐

> **研究线长期对齐 owner。** 本文件定义 process assessment 的角色、身份和证据边界；不保存某轮 scorer、seed、target、panel 数字或实现日志。

## 1. 为什么不能只依赖 terminal-only credit

复杂 cognition 中，request、prediction、intermediate constraint update、Goal maintenance 和 branch selection 可能对同一个远端结果有不同贡献。把全部 terminal scalar 沿整条 ThoughtEvent DAG 回灌，会丢失步骤身份，也无法区分“有最终成功信号”和“知道哪一步真正推进了任务”。

因此 process assessment 应评价真正获得证据的 cognition step；terminal outcome 负责 trajectory-level calibration、assessor reliability calibration 和无法局部评价的残余后果。

## 2. Assessor 是角色/协议，不是永久中心网络

允许的 evidence source 包括：

1. objective/world evidence：后来实现的物理事实、prediction settlement 或可核验 constraint；
2. other-entity/knowledge evidence：带 source identity、confidence 和 later calibration 的传播证据；
3. self-assessment：主体 graph 的独立路径，但必须有时间、路径或证据分离；
4. manual/task-specific middleware：用于先验证 transport 和可识别性，不是最终智慧来源。

禁止新增永久 `TeacherNetwork`、centralized critic、semantic reward owner、固定 Goal/Q owner 或把 assessor 变成自封闭真值系统。

## 3. Assessment record 的最低身份

一个 process-assessment record 至少要能表达：

- target subject/entity；
- target cognition identity，通常是 ThoughtEvent identity 加 `cognition_ordinal`；
- assessed aspect，例如 prediction correctness、request information gain 或 intermediate constraint progress；
- assessor source kind，必要时还包括 source subject/entity identity；
- bounded score/payload、evidence/confidence、assessment tick、delay/horizon；
- 可选的 evidence/provenance event identity。

confidence 是证据强度，不是永恒 authority。不同 source 不能被静默压成同一个 reward scalar；source reliability 必须允许被 later ordinary outcome 校准。

## 4. 主体路径与隔离

scorer、答案、正确 target/query/Action、Goal label 和 selector 不能进入被验证主体的 forward input。assessment 只能在声明的 boundary 通过 identity-bound carrier 或既有 feedback owner 运输；transport 成功不等于主体已消费、比较或理解 evidence。

同一次 activation 不能直接产生 prediction，再以同一状态自评“正确”并立即强化自己；优先要求 later realized fact、独立 constraint path、alternate branch、历史 evidence 或其它 entity 的时间/路径分离。

## 5. 可复用 substrate 的解释

ThoughtEvent arena、ordered cognition identity、prediction settlement、ordinary feedback/plasticity 和 bounded process-credit carrier 可以共同提供结构性 transport substrate。它们各自的实现/资格状态以 registries 和 results 为准；本文只规定：

- identity、row、serial、tick、owner 和 provenance 必须 exact；
- stale、same-tick、future、remapped、ambiguous 或缺失 evidence 必须 fail closed；
- carrier lifecycle staging/consumption 是生命周期合同，不是 semantic consumer；
- ordinary feedback update 不能单独命名为 process-credit learning；
- controlled context 或 supplied scorer 不能外推为 autonomous assessor、Goal usefulness 或 entity solving。

## 6. 可接受的 process-credit 资格

要声称 process-credit 对 cognition 有因果作用，至少需要：

1. 相同 evidence multiset 下的 identity shuffle 能被区分；
2. process-cut、memory-cut、settlement/provenance-cut 等切断相应路径；
3. 学习变化能在 ordinary policy/world consequence 中显化，而不是只在 observer bias 中出现；
4. assessor source、delay、confidence 和 failure/zero records 保持可审计；
5. terminal outcome 能发现并校准错误 assessor，而不是由 assessor 自己定义成功。

这类资格仍只说明“身份绑定的过程信用 transport/学习”覆盖的方面，不自动证明 Goal、真实 usefulness、general solver、value/Q/planner、自然实体求解或跨代 selection。

## 7. 与催化筛选的边界

催化筛选需要 ordinary-consequence cross-generation selection。process credit 的存在、controlled exposure、observer-side producer recording、transport/lifecycle accounting 或普通 feedback 更新，都不能替代：

- 普通随机探索形成联合可审计 exposure；
- 主体 lifetime learning 的 causal cut 证据；
- 学习结构在普通生命周期后果下的跨代 heredity/fitness 差异。

三道门必须独立验证；任何一门未闭合时，催化筛选保持 `HOLD`。

## 8. 文档边界

具体 scorer、协议、target、停止条件、运行记录和冻结 assessment 分别归 `docs/迭代/`、machine registries 与 `docs/results/`；当前任务归 `docs/PROJECT_STATUS.md`；工作流处置归 `docs/WORKFLOW_PROFILES.md`。本文不接受“每轮追加一节”的更新方式；只有跨迭代规则变化时才修改，并必须说明旧边界为何失效。
