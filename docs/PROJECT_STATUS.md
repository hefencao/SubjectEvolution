# SubjectEvolution 当前项目状态
版本：**0.283.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。实验树按 manifest `experiment_tree_navigation` 恢复，不从最近聊天或整个历史迭代目录反推 current authority。

## 1. 当前主任务
C1/O1 的表示、inheritance、generic relation mutation 与 birth lifecycle 已在 v0.611 机械闭合；v0.612 source audit 进一步**正式准入一个 default-off shared `GenomeOrganization` substrate implementation**。该实现尚未开始/未 FULL；下一 P0 是 `[EVOLVE-SUBJECT]` 工程实现。

## 2. 当前结论
- v0.611 已证明两个 relation plane 的 mutation/lifecycle mechanics 可独立存在：disabled plane **0 draw**，`L0O0/L0O1/L1O0/L1O1` draw footprint分别为 `(0,0)/(0,3)/(4,0)/(4,3)`，另一 plane 的启用不会改变本 plane结果；
- C1 linkage mutation 使用独立 `CHLK` namespace，`FORM/BREAK` invalid proposal只记一次 no-op reason，禁止 retry-until-valid；same-birth C1 mutation不回写当前 child origins，只改变 future meiosis linkage map；
- O1 `organization_ref` 跟随对应 structural GeneRef parental origin继承，使用独立 `ORGN` namespace做 same-birth mutation，再编译 current newborn manifest；dormant target不形成 hidden bridge，非法 GeneRef fail-closed；
- caller parent swap 后 relation inheritance + mutation + accounting exact；batch order不改变 child state；`CHLK/ORGN` 与现有 `NGLK/FPLA` namespace均无碰撞；
- C1/O1 可共享一个 `GenomeOrganization` persistence/birth/checkpoint transaction，但 linkage 与 ownership是两个独立 plane，必须可分别 enable/disable/account，`chromosome != owner`；
- v0.612 已冻结第一 shared slice：独立 Runtime genotype sidecar持久化 C1/O1 relation genotype；`SubjectVMStorage.structural_array_names()`保持 graph phenotype owner，不混入 organization genotype；derived manifest/worklist不 checkpoint，birth/restore/clone/compaction后从 relation genotype + final expressed phenotype deterministic rebuild；
- two-parent C1 只在现有 whole-locus copy前改变 parental-origin covariance；O1按 final structural origin继承。既有 structural birth mutation保持原 owner/order，随后才执行 CHLK/ORGN relation mutation并编译 current manifest；
- 第一 owner-plan只准入 scheduling metadata：真实 `execute_activation()` 必须保持 phase/node/incoming-edge canonical order并与 dense path **exact parity**，不允许 tolerance-only 或借 owner reorder改变浮点归约；
- 旧 `MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY` umbrella仍 `HYPOTHESIS_ONLY`；被准入到下一机械层的是更具体的 C1/O1 relation candidates，不代表 fixed-K prototype或 fully dynamic ownership被接受。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.612 shared implementation admission complete；default-off `GenomeOrganization` engineering已准入。
- `[EVOLVE-SUBJECT]`：下一 P0 正式实现 shared GenomeOrganization sidecar/compiler/lifecycle/checkpoint/real-executor parity；必须推进工程版本/schema并完成 bounded FULL 后才可接受。
- `[ENGINEERING]`：未来第一 implementation若准入，C1/O1可同一 ABI work unit实现，但四种 enable组合必须互不偷启，且需要真实 shared impact validation。
- `[DOC-GOV]`：active path推进到 admission；历史 fixed-locus/NGLK/latent-owner negatives继续只作 ancestor/context，不反向锁 current proposal status。
- `[EVOLVE-ENV]`：无活动环境变更。
- `[BRANCH-EXP]` / `[PARAM-EXP]`：当前无需要拆出的 competing representation sibling。

## 4. 下一唯一 P0
`IMPLEMENT_SUBJECT_VM_SHARED_GENOME_ORGANIZATION_SUBSTRATE`

## 5. 科学边界
下一单元是 accepted shared `[EVOLVE-SUBJECT]` implementation：实现 config + independent `GenomeOrganization` sidecar + single/two-parent relation heredity/mutation + deterministic manifest rebuild + checkpoint/restore/clone/death/compaction + real SubjectVM owner-plan exact parity。仍禁止 owner execute/read/write权限、owner memory/value/learning、lifetime refresh、Knowledge integration与暂停的86D WIP。

## 6. validation governance
稳定治理锚点 **SG-11G4** / `12b18282`；当前 v0.612 admission review无 shared runtime，使用 governance + PARAMETER；下一 shared implementation涉及 config/runtime/checkpoint/identity，必须推进工程版本并使用 bounded FULL，同一 report逐 batch resume至 complete+passed。
