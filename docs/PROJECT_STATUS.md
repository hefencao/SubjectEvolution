# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.968 已完成 typed structured operation-field readout 的 study-local机械预检。30/30 source facts、20/20 contracts通过，0 Simulation / 0 world step / 0 shared runtime change。固定ENUM可由一个graph contributor同时产生5个不同logit；zero-score是exact `[0.2]*5`，4096 deterministic draws覆盖5/5 physical options，因此“备选项是否存在”不再依赖per-option node host。

动态REFERENCE的shared scorer也通过score/probability slot-permutation exact equivariance，但发现一个必须在shared implementation前修正的随机边界：existing ordered inverse-CDF categorical sampler对slot permutation并非pathwise stable-target invariant。固定counterexample subject2在两种slot order分别选中9001/9004。study-local只在sampling boundary按stable structural ID canonicalize valid options，score保持ID-blind；修复后同counter两种slot order均选中stable target9003且random key exact一致。

field Learning也已接上现有owner：target/argument score-function component可分别重构并精确相加；arbitrary field node-state adjoint经existing activation causal trace对node bias与edge forward-gate的analytic gradient分别 `0.0187327 / 0.1049032`，finite difference `0.0187302 / 0.1049040`；existing feedback plasticity随后实际更新3个现有learned targets。无需第二persistent field learner。

active experiment：`PREFLIGHT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT`

next：`REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SHARED_MECHANISM_ADMISSION_SOURCE_FIRST`

## 2. 当前网络结构

- current production仍是86D fact-only input、24D ThoughtToken、legacy Action ports8..15、argument ports16/17/18/22/23；本轮没有修改这些shared bytes。
- proposed typed readout机械reference：ENUM physical identity basis、REFERENCE shared neutral descriptor scorer、SCALAR separate projection。
- dynamic reference score不读取stable ID/slot；stable ID只在sampling boundary用于structural canonical order和sampled sidecar materialization。
- field categorical sample使用stateless counter identity，不改变ordinary Action draw/key。
- field score component可投影到existing policy eligibility carrier，并继续由current graph-owned feedback plasticity更新node learned bias/edge learned gate。
- legacy pre-mask candidate codebook继续是compatibility/control owner。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| fixed ENUM all-option reachability | one contributor→5 logits；zero-score5/5探索 | MECHANICALLY QUALIFIED |
| dynamic reference score permutation | exact | MECHANICALLY QUALIFIED |
| raw ordered categorical pathwise permutation | counterexample exists | GAP LOCATED |
| stable-sidecar canonical reference sampling | same stable target under slot permutation | MECHANICALLY QUALIFIED refinement |
| field target/argument credit decomposition | exact component sum/cuts | MECHANICALLY QUALIFIED |
| field adjoint→existing causal trace | node/edge finite-difference pass | MECHANICALLY QUALIFIED |
| existing feedback plasticity reuse | 3 learned targets updated | MECHANICALLY QUALIFIED |
| full descriptor current-scale cost | 768 B/entity, ~222 illustrative multiplies, 0 graph reruns/option | BOUNDED reference |
| shared structural owner | storage/mutation/checkpoint/RNG/GPU未准入 | **ACTIVE REVIEW NEXT** |
| E/F H128 / transfer / G / Selection | shared mechanism未落地 | HOLD |

## 4. 下一动作

做shared mechanism admission source review，不运行Simulation。需要冻结：readout coefficients怎样成为whole-node structural allele而不是第二policy genome；mutation/recombination/checkpoint/clone语义；reference production究竟用bounded vectorized stable-sort还是option-keyed counter；field eligibility如何与ordinary Action eligibility additive coexist而不overwrite；scalar derivative/provenance最小ABI；legacy pre-mask route mutual-exclusion/compatibility；CPU/GPU SoA布局与实际成本。只有一般价值、owner边界和实现成本都成立，才准入shared implementation。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。当前v0.915属于`[EVOLVE-SUBJECT]`，shared engineering已FULL accepted；下一单元回到`[MAIN-EXP]` source-first scientific activation review。
