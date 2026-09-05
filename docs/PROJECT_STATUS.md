# SubjectEvolution 当前项目状态
版本：**0.284.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。实验树按 manifest `experiment_tree_navigation` 恢复，不从最近聊天或整个历史迭代目录反推 current authority。

## 1. 当前主任务
v0.613 已完成并接受 default-off shared `GenomeOrganization` substrate。bounded FULL 以 baseline `80d76e70` 在冻结 source fingerprint `bf952b1fb325885503ad8ab1e16faf1714296703d96001c06995cde2d750b962` 上完成 **63/63 core batches、294 files、5 shards，`complete=true && passed=true`**。当前唯一 P0 回到 unified structured Knowledge 的 source-first admission review。

## 2. 已接受的 GenomeOrganization 工程事实
- 工程版本 `0.284.0`；SubjectVM runtime checkpoint schema 为 `v28`。
- `GenomeOrganization` 是 `SubjectVMRuntime` 独立 genotype sidecar，不进入 `SubjectVMStorage.structural_array_names()`；authoritative relation只有 `link_neighbor_a/link_neighbor_b/organization_ref`。
- derived owner manifest/handle/worklist不 checkpoint；initialize、birth、restore、clone/compaction后由 relation genotype + final expressed phenotype deterministic rebuild。
- C1 linkage只改变 two-parent parental-origin covariance；无 shared bond时与历史 fixed-locus origin exact。same-birth CHLK mutation只影响 future meiosis。
- O1 `organization_ref` 跟随对应 structural locus最终 parental origin继承；existing structural mutation后执行 ORGN mutation，因此可改变 current newborn manifest。
- single/two-parent birth都把 relation sidecar纳入 fail-closed lifecycle；two-parent graph + relation genotype共同 scratch/validate/publish。
- v28 disabled mode不分配sidecar、不写payload；legacy checkpoint + disabled feature兼容，legacy checkpoint + enabled feature fail-closed。
- real `execute_activation()` 已消费 owner-plan scheduling metadata，但仍保持 canonical phase/node/incoming-edge/output/trace order；dense-vs-owner-plan exact parity已验证。
- unified production profile仍保持 `GenomeOrganization` disabled；旧 `MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY` umbrella继续 `HYPOTHESIS_ONLY`。

## 3. 验证
- dedicated GenomeOrganization contracts：**15/15 PASS**；
- GenomeOrganization + fixed-locus + two-parent focused：**44/44 PASS**；
- FULL-owned SubjectVM checkpoint/runtime focused：**380/380 PASS**；
- current-state governance：**170/170 PASS**；governance：**16/16 PASS**；
- bounded FULL：**63/63 batches、294 core files、5 shards、0 failure/timeout，complete+passed**；
- G016 line-budget：PASS，核心 relation/compiler owner独立在 `src/se/subject_vm/genome_organization.py`，未提高中央阈值。

这些结果只证明 shared hereditary-organization mechanics、compatibility与exact executor parity；不证明 owner organization改善行为、fitness或Selection。

## 4. 类型化任务进度树
- `[MAIN-EXP]`：v0.612 implementation admission complete；下一 P0 是 `REVIEW_UNIFIED_SUBJECT_GRAPH_STRUCTURED_KNOWLEDGE_PROPAGATION_ADMISSION`。
- `[EVOLVE-SUBJECT]`：v0.613 shared GenomeOrganization **implemented + FULL validated + default-off accepted**；提交标题固定为 `[EVOLVE-SUBJECT] heredity: implement shared genome organization substrate`。
- `[ENGINEERING]`：本轮无独立 semantic-preserving repair；historical COMM-C7 replay version drift继续作为 research-tier历史债务，不混入本提交。
- `[DOC-GOV]`：active state已从 FULL-pending推进为 accepted；下一 knowledge node只登记为 pending，不在本提交内执行。
- `[EVOLVE-ENV]`：无活动环境变更。
- `[BRANCH-EXP]` / `[PARAM-EXP]`：当前无 competing representation sibling。

## 5. 下一唯一 P0
`REVIEW_UNIFIED_SUBJECT_GRAPH_STRUCTURED_KNOWLEDGE_PROPAGATION_ADMISSION`

下一单元从新的 canonical main建立 `[MAIN-EXP] knowledge:` source-first review：复核 legacy transfer、physical SignalEvent、storage/verification、Subject Graph ingress 与 GenomeOrganization recipient substrate，冻结一个 unified knowledge owner边界。Knowledge-OFF是后续 ablation/control，不是 Knowledge-ON integrated evolution 的资格前置。

## 6. 仍然禁止外推
当前 acceptance不自动准入：owner execute/read/write权限、owner activation、owner memory/value/learning、lifetime membership refresh、fixed-K prototype vocabulary、variable-length genome、Knowledge shared implementation、暂停的86D migration、Goal/solver、fitness/Selection或V7。

## 7. validation governance
稳定治理锚点保持 **SG-11G4** / `12b18282`。本 shared-runtime单元最终 authority为 bounded FULL，已在 baseline `80d76e70` 完成；research suite不属于该 FULL。下一 knowledge source-first review若不改 shared runtime，应按其真实 impact使用 PARAMETER/DOCS，而不能因本轮刚做过 FULL机械继承验证等级。
