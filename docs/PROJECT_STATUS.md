# SubjectEvolution 当前项目状态

版本：**0.292.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.973 已完成 structured-field conditional E/F donor representation panel 的**冻结预注册**，本轮仍然没有执行 H128。

正式target：

`studies/cognition_structured_field_conditional_ef_donor_representation_panel_v1/target.json`

canonical SHA：`3cf1a5f9c58ccf3462f6b943c9ef5d3de791a9086c7688f103b85174a07f94e9`；runner SHA：`3c206213754e5a12ef351a26a111724ac92df66d2d86b490280732f7059465f9`；assessor SHA：`57976f419e537ec165fb558502f705f9296eeb8bb9841a65439c88ca168ed93f`。preexec validate-only **25/25 PASS**，且 `fresh_task_simulations_constructed=0`、`Simulation_step_calls=0`、`H128_executed=false`。

source不再搜索：直接使用v0.972 hidden/task-outcome-blind v16 snapshot。E固定generation4096 first8 `[4,8,52,55,69,80,82,89]`；F固定generation1024 first8 `[11,20,47,67,106,108,129,139]`。source file SHA仍为 `8098fbfa6d4ed9ffce1bb498ab91bec62aa8a1bd7525c53ecb4ff1cce3ef856d`，每axis包含当前42个structural arrays且不含acquired state。

新panel把旧E/F科学合同迁到typed final-field owner：

- E：`hidden_X=0..3`严格对应physical SHARE coordinates **1..4**；
- F：四个neutral lifecycle roles继续用现有6D shared REFERENCE scorer，不恢复old scalar-energy-only cue；4个具体identity按4个cyclic permutations轮换role，使每个identity每4 episode访问全部roles；
- task config显式把typed-field categorical credit接到已有 `sampled-policy-decision-v1` feedback-plasticity consumer；这是v0.968已经资格化的existing Learning owner，不新增learner；
- formal task里founder initialization和structured-field mutation都OFF，v0.972结构在3步task-independent pre-source warmup之后byte-exact安装，learned/dynamic state重新要求fresh-zero。

每unit冻结：3 warmup + H128 + readout。E每source readout 3步；F从旧18-arm Y-vs-Z间接对比收紧为4个direct heldout slot permutations，pre4 + post intact/cut8，共12步。16个unit总budget仍为 **2216**：48 warmup + 2048 H128 + 120 readout。完整8-source denominator与 `D0R→D2` typing、learned-delta causal cut、ordinary24D carrier要求全部保留。

active experiment：`PREREGISTER_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL`

next：`EXECUTE_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_RAW`

## 2. 当前网络结构

- production ordinary input仍86D、ThoughtToken仍24D、Knowledge packet bytes不变；ordinary Action仍由existing categorical policy owner决定。
- typed final-field owner是whole-node 12D slab：ENUM5 + REFERENCE6 + SCALAR1。v0.973没有修改shared runtime/config，只在study task config中打开已accepted field owner。
- categorical target/argument credit进入existing sampled-policy causal eligibility，再由existing distributed feedback plasticity消费；没有第二套persistent field learner。
- E四个raw-resource责任是physical ENUM coordinates1..4；coord0是energy，不属于E raw axis。
- F四role完全由production working-set已有neutral facts构成；stable ID只作为identity sidecar/canonical sampling，不进入semantic score。
- task founder OFF、field mutation OFF；v0.972 source是固定研究条件，不在H128中继续发育。
- E/F允许不同donor source。本阶段只测各axis独立Learning，尚未声称同一结构天然同时承担E+F。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| typed final-field shared owner | v0.970 fresh FULL accepted | CLOSED engineering |
| E/F v16 source supply | hidden/outcome-blind first8 frozen | QUALIFIED source-conditioned |
| E physical responsibility | coords1..4 | FROZEN H128 |
| F target-role representation | neutral6D rank3 four-way lifecycle geometry | FROZEN H128 |
| field categorical Learning credit | existing policy-decision eligibility → existing feedback plasticity | FROZEN, no new learner |
| H128 donor Learning | target/runner/assessor frozen，尚无outcome | **RAW EXECUTION NEXT** |
| learned-delta necessity / ordinary24D carrier | assessor已冻结，尚无结果 | TEST NEXT |
| natural E source prevalence | generation4096仍很深 | OPEN development debt |
| transfer / G / fitness / Selection | donor Learning尚未评估 | HOLD |

## 4. 下一动作

唯一下一P0是single-use raw execution：

`EXECUTE_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_RAW`

执行约束：

1. 只能从clean prereg commit执行冻结runner，`--max-workers 16`；
2. external result root创建即consumed；禁止retry/resume/replacement/延长H；
3. 16个unit、2216 logical task steps必须完整，不得按早期结果删source或加readout；
4. raw runner只记录原始数据，不做D分类；
5. 任一fixture/source/hash/worker异常即`EXECUTION_INVALID_NO_RERUN`；
6. raw结束后另开独立source-first assessment/result unit；transfer/G/fitness/Selection继续不执行。

## 5. 类型化任务进度树

当前任务类型只表达work unit主要效果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。v0.973属于`[MAIN-EXP]` preregistration；下一unit是独立`[MAIN-EXP]` raw execution。
