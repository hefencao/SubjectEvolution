# SubjectEvolution 当前项目状态
版本：**0.283.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。实验树按 manifest `experiment_tree_navigation` 恢复，不从最近聊天或整个历史迭代目录反推 current authority。

## 1. 当前主任务
C1 homologous chromosome linkage 与 O1 gene-relational birth ownership 已完成表示、inheritance、generic relation mutation 与 birth lifecycle 的 study-local mechanical closure：v0.611 为 **5/5 tests、20/20 checks PASS**。两个具体 relation proposal 现进入 shared `GenomeOrganization` implementation admission review；shared `src/` implementation 仍未准入。

## 2. 当前结论
- v0.611 已证明两个 relation plane 的 mutation/lifecycle mechanics 可独立存在：disabled plane **0 draw**，`L0O0/L0O1/L1O0/L1O1` draw footprint分别为 `(0,0)/(0,3)/(4,0)/(4,3)`，另一 plane 的启用不会改变本 plane结果；
- C1 linkage mutation 使用独立 `CHLK` namespace，`FORM/BREAK` invalid proposal只记一次 no-op reason，禁止 retry-until-valid；same-birth C1 mutation不回写当前 child origins，只改变 future meiosis linkage map；
- O1 `organization_ref` 跟随对应 structural GeneRef parental origin继承，使用独立 `ORGN` namespace做 same-birth mutation，再编译 current newborn manifest；dormant target不形成 hidden bridge，非法 GeneRef fail-closed；
- caller parent swap 后 relation inheritance + mutation + accounting exact；batch order不改变 child state；`CHLK/ORGN` 与现有 `NGLK/FPLA` namespace均无碰撞；
- C1/O1 可共享一个 `GenomeOrganization` persistence/birth/checkpoint transaction，但 linkage 与 ownership是两个独立 plane，必须可分别 enable/disable/account，`chromosome != owner`；
- 下一 review 只判断第一 shared slice 是否准入：若准入，仅允许 relation persistence/inheritance/recombination/mutation、deterministic birth manifest、checkpoint/clone/probe与真实 SubjectVM dense-vs-owner-bucket exact-parity mechanics；owner execute/read/write、memory/value/learning、lifetime refresh继续分离；
- 旧 `MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY` umbrella仍 `HYPOTHESIS_ONLY`；被准入到下一机械层的是更具体的 C1/O1 relation candidates，不代表 fixed-K prototype或 fully dynamic ownership被接受。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.611 mutation/lifecycle mechanical preflight complete；下一 P0 是 shared GenomeOrganization implementation admission source-first review。
- `[EVOLVE-SUBJECT]`：shared GenomeOrganization sidecar/compiler仍 HOLD；只有下一 review 明确准入后才能进入 implementation，且必须按 shared runtime impact 支付版本/schema/FULL。
- `[ENGINEERING]`：未来第一 implementation若准入，C1/O1可同一 ABI work unit实现，但四种 enable组合必须互不偷启，且需要真实 shared impact validation。
- `[DOC-GOV]`：active path推进到 admission；历史 fixed-locus/NGLK/latent-owner negatives继续只作 ancestor/context，不反向锁 current proposal status。
- `[EVOLVE-ENV]`：无活动环境变更。
- `[BRANCH-EXP]` / `[PARAM-EXP]`：当前无需要拆出的 competing representation sibling。

## 4. 下一唯一 P0
`REVIEW_SUBJECT_GENOME_ORGANIZATION_SHARED_IMPLEMENTATION_ADMISSION`

## 5. 科学边界
下一单元仍 zero-Simulation/source-first，只冻结 shared `GenomeOrganization` 的最小 storage/config/schema、GeneRefCode、single/two-parent transaction顺序、derived manifest rebuild authority、checkpoint/clone/compaction、真实 SubjectVM dense-vs-owner-bucket parity合同与 FULL/版本要求。review本身不得改 shared `src/`，不得接 owner behavioral consumer，也不得恢复 paused 86D WIP。

## 6. validation governance
稳定治理锚点 **SG-11G4** / `12b18282`；当前 v0.611 mechanical preflight无 shared runtime，使用 governance + PARAMETER，不运行 bounded FULL；若后续 shared implementation被准入并实施，则必须使用 bounded FULL。
