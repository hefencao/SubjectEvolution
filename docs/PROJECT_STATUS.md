# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.963在执行 E/F H128 前发现并关闭了一个重要设计混淆：v0.897全部19条 dual-parameter native-writer source 虽然 writer 19/19、v0.898 same-slot heldout learned-dependent full candidate 6/19，但19条都共享 literal trace roles `{entity2, SHARE12, argument23(coord4)}`。lifetime Learning不会 retarget heritable `node_trace_port`，因此这些source没有E的raw-coordinate备选，也没有F的entity-slot备选。直接跑E/F会把结构缺项误判成Learning失败。

为避免再开 supply grid，本轮 exact 重放 v0.951 已冻结的4096 lineages×generation0..8（32768 historical births，zero world）。g8已有 SHARE=81、Learning-ready=791、SHARE+ready=22，但从g0到g8 **multi-raw-role始终0/4096，multi-entity-role始终0/4096**。当前16-node、one-trace-port-per-node表示若完整预存 `SHARE+4 raw+4 entity` literal basis，至少需要9个distinct trace nodes（56.25% node capacity）。这说明active断点是 representation width + developmental supply，而不是writer/feedback或已执行的E/F negative；schema理论上仍可表达多role。

active experiment：`DESIGN_GENERIC_SUBJECT_VM_POST_AUTONOMOUS_CONDITIONAL_EF_DONOR_REPRESENTATION_REENTRY`

next：`REVIEW_GENERIC_SUBJECT_VM_ALTERNATIVE_ROLE_VOCABULARY_REPRESENTATION_BOUNDARY_SOURCE_FIRST`

## 2. 当前网络结构

- 单一统一Subject Graph；4个调度/发育region，总容量16 nodes / 16 edges，region不是固定语义模块。
- 每个node只有一个heritable `node_trace_port`；current candidate ABI用entity-reference ports `0..4`、SHARE action port `12`、argument ports `(16,17,18,22,23)`。E四个raw alternatives对应`17,18,22,23`。
- lifetime Learning只更新learned continuous deltas，不改变discrete trace-port identity；多离散候选必须在task entry结构中已有相应role。
- `signal_target_projection`当前disabled且属于physical SIGNAL路径，不是Action candidate target选择器。
- `SubjectVMStorage.structural_array_names()`定义41个whole-node/whole-edge heritable fields；single-parent heredity复制base alleles，lifetime learned/dynamic state不遗传。
- founder initializer只为现有heritable structural surface提供t=0 role-neutral variation；production default仍OFF；NGLK/GenomeOrganization/two-parent未由Knowledge线授权。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| autonomous full operation + dual parameter local Learning | v0.897 target+argument dual write 19/19 | POSITIVE component |
| donor same-slot heldout identity reuse | v0.898 learned-dependent full candidate 6/19 | POSITIVE bounded |
| alternative raw/entity role vocabulary | v0.897 all19 fixed single roles；v0.951 g0..g8 multi-raw=0、multi-entity=0 | **ACTIVE representation/development boundary** |
| E raw-coordinate / F cue+slot structured responsibility | 当前source在task entry缺非平凡备选，H128未执行 | PARK pending boundary review |
| donor wire quantization | repeated ordinary Learning 6/6 any-wire | POSITIVE |
| controlled receiver learned-content use | v0.904/v0.906 addressed physical content causal reuse 7/7 | POSITIVE component |
| natural readable receiver content dose | changed-value readable overlap 0 | UNQUALIFIED / no same-panel expansion |
| ordinary directional communication Selection | C8e 4/8 positive，未达7/8 gate | CLEAN NEGATIVE / HOLD |
| E/F/G transfer-composition apparatus | v0.820/v0.821 mechanically qualified | DOWNSTREAM after D |

## 4. 下一动作

做 alternative-role vocabulary representation/development source-first review。只比较：浅代际供给不足、one-port-per-node宽度成本、已accepted generic organization/development substrate以及“暂时PARK E/F”之间的解释和代价。不得为了过E/F按hidden X/Y旋转port、挑source、加scalar decoder或task scaffold；不得直接启GenomeOrganization/two-parent/lifetime structural retargeting，也不调founder/rate/depth。review前不跑fresh Simulation。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。当前v0.915属于`[EVOLVE-SUBJECT]`，shared engineering已FULL accepted；下一单元回到`[MAIN-EXP]` source-first scientific activation review。
