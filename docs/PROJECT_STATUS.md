# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.969 已完成 typed structured operation-field readout 的 shared-mechanism admission source review。30/30 source facts、25/25 admission contracts通过，0 Simulation / 0 world step / 0 shared runtime change。结论从“mechanics可行”推进为**default-off shared implementation 正式准入**，下一步直接进入 `[EVOLVE-SUBJECT]`，不再追加同类preflight。

准入实现采用一个whole-node structural coefficient slab：disabled `[entity,node,0]`、enabled `[entity,node,12] float32`。关闭时payload `0 B/entity`；开启时完整语义代价仍是 `768 B/entity`，约为当前3216 B/entity SubjectVM arrays的23.88%，131072 entities时约96 MiB。第一版明确不使用low-rank/quantization偷偷把性能优化变成能力先验。

REFERENCE直接复用当前 EntityRelationWorkingSet 已有6个中性facts；stable ID只做sampling canonical order和selected sidecar materialization，不进入score。categorical target/argument marks按 Action→target→argument 固定顺序additive进入existing policy eligibility/causal trace/feedback plasticity，不增加第二learner。SCALAR可输出但direct scalar-specific delayed-credit尚未资格化，第一版不得外推为scalar Learning。

active experiment：`REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SHARED_MECHANISM_ADMISSION_SOURCE_FIRST`

next：`IMPLEMENT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT`

## 2. 当前网络结构

- production仍是86D fact-only input、24D ThoughtToken、existing ordinary categorical Action authority与现有 ActionIntent/world settlement；v0.969没有修改shared bytes。
- admitted typed final-field owner：ENUM fixed physical basis + REFERENCE shared 6D neutral descriptor scorer + separate SCALAR projection。
- hereditary coefficients归whole-node structural allele，不增加第二policy genome；single-parent、two-parent fixed-locus和GenomeOrganization继续以node locus为组织单位。
- implementation storage将采用单一conditional slab；v15→v16只允许disabled old checkpoint零宽兼容，enabled缺失hereditary coefficients必须fail-closed。
- field RNG使用独立stateless stream，ordinary Action stream/key保持exact；REFERENCE按stable sidecar canonical order做pathwise permutation-safe sampling。
- legacy pre-mask candidate route继续保留为hypothetical/control，但启用新schema时不能与新readout竞争final parameter authority。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| typed field mechanics | v0.968 30/30 + 20/20 | QUALIFIED |
| shared owner / heredity | whole-node structural slab可直接复用现有locus owner | **IMPLEMENTATION ADMITTED** |
| disabled memory | zero-width slab, 0 payload B/entity | ADMITTED CONTRACT |
| enabled full semantic memory | 768 B/entity；131072约96 MiB | EXPLICIT COST / future optimization |
| REFERENCE descriptor | existing neutral6D working-set facts | ADMITTED |
| stable-ID sampling | structural canonical order only，score blind | ADMITTED |
| target/argument categorical credit | existing additive policy eligibility + causal trace | ADMITTED |
| SCALAR direct delayed credit | 未机械资格化 | HOLD / no claim |
| storage/runtime schemas | v16 / v32 required in implementation | NEXT |
| project version | 0.292.0 required in implementation | NEXT |
| E/F H128 / transfer / G / Selection | implementation尚未完成 | HOLD |

## 4. 下一动作

直接实现 `IMPLEMENT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT`：新增default-off shared config和pure readout module；single 0/12-width whole-node slab；generic topology coefficient mutation；v16 storage/v32 runtime checkpoint；isolated stream97；post-Action final field materialization；categorical field additive causal credit；focused compatibility/permutation/heredity tests。shared SubjectVM semantics改变，因此实现完成后必须跑 impact-required bounded FULL并升版本到0.292.0。不得在同一单元顺手启动H128/transfer/G/Selection，也不得宣称scalar-specific Learning。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。v0.969属于`[MAIN-EXP]` shared-mechanism admission；下一单元是`[EVOLVE-SUBJECT]` shared implementation。
