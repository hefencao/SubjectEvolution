# SubjectEvolution 当前项目状态
版本：**0.288.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`REVIEW_EPISTEMIC_LEGACY_CULTURAL_ROOT_DIAGNOSTIC_NAMESPACE_SOURCE_FIRST` 已完成：**15/15 source facts + 20/20 contracts，4/4 focused PASS**。这是v0.650 ObjectiveItem repair的development validation继续前进后暴露的第二个、独立的shared compatibility blocker。

## 2. namespace结论
- `dynamic-knowledge-epistemic-v1`禁止legacy seeded/catalog knowledge、legacy KnowledgeSystem transfer和legacy learning/router。
- epistemic `KnowledgeArena.content_id`由receiver-local `ThoughtTokenPayloadStore`拥有，不是global `KnowledgeCatalog` id。
- legacy `root_content_id()`只定义在KnowledgeCatalog。
- `long_run_diagnostics()`已经在`catalog.size==0`时返回零root metrics；`active_transferred_root_presence()`是遗漏同一guard的单点。

因此catalog为空时legacy cultural-root presence必须返回typed empty arrays；不能把local payload id映射/伪装成global root。

## 3. 工程链状态
canonical main仍为0.288.0，尚未包含任何shared repair。下一engineering lineage必须依次实现：
1. v0.650已授权的ObjectiveItem same-step dead-target invalidation；
2. 本review授权的catalog-empty legacy-root diagnostic guard。

最终engineering版本目标0.290.0；checkpoint/storage schema均不变。

## 4. 下一动作
唯一P0：`REPAIR_EPISTEMIC_LEGACY_CULTURAL_ROOT_DIAGNOSTIC_NAMESPACE`，与pending ObjectiveItem repair在同一线性engineering branch中保持原子commit。完成后重跑baseline/composed F1 5201、重新preflight runtime-request pipeline，并做bounded FULL。全部通过前fresh runtime-request family继续HOLD。
