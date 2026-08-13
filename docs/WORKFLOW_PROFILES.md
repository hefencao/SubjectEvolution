# 工作流档位

本文档把“是否进入 main”“验证多深”“是否冻结科学结果”“是否生成交付物”拆成独立选择。实验轮次、分支存在或结果包生成都不会自动触发完整测试和 release。

## 1. 先选择集成处置

| 处置 | 默认适用 | 版本与 main |
|---|---|---|
| `HOLD` | 参数探索、竞争分支、尚未形成重要证据的正式/非正式实验 | 不升 main 版本，不写 CHANGELOG，不给 merge/tag |
| `PROMOTE` | 可复用工具、重要证据、被选默认参数、真实修复 | 从 main 新建 `promote/<scope>`，挑拣或重做 |
| `ARCHIVE` | 已终止方向、无状态变化的负结果、一次性诊断 | 只保留项目外 record/evidence/snapshot |

`[PARAM-EXP]` 和 `[BRANCH-EXP]` 默认是 `HOLD`。科学结果可以冻结在项目外证据包中而不进入 main。main 版本只在 `PROMOTE` 后更新。

## 2. 验证等级

| 等级 | 适用范围 | 必要验证 | 默认不要求 |
|---|---|---|---|
| `DOCS` | 只改活动文档、治理规则、说明 | 版本一致性、文档治理测试 | 模块测试、全量分片、parity |
| `PARAMETER` | 参数、配置、study 定义、局部 analysis 或结果 fixture；共享运行时不变 | 明确列出的 study/analysis 测试、版本检查；纯数据变化可显式 `--allow-no-tests` | 全量分片、checkpoint 全链、release |
| `SCOPED` | 局部代码、测试、CLI 子命令，影响边界清晰 | 直接测试 + 文档/版本合同 | 全量分片、parity、重放 |
| `INTEGRATION` | 跨模块接口、共享工具、workspace、workflow、公共 CLI | 直接测试 + 受影响合同/归档/workspace 集成测试 | 默认不跑全部科学测试 |
| `FULL` | 共享 runtime、checkpoint/config schema、广泛公共接口，或 promotion 审查要求 | `core` deterministic test shards；特定研究测试按对应 study 显式运行 | distribution/replay 可另选 |
| `RELEASE` | main 版本发布前的源码与 distribution 验证 | `FULL` + parity + portable docs + distribution audit | patch replay 与归档属于 `RELEASE-HANDOFF` |

标准命令：

```bash
se-validate --profile docs
se-validate --profile parameter --test tests/test_specific_study.py
se-validate --profile scoped --test tests/test_changed_module.py
se-validate --profile integration --test tests/test_changed_interface.py
se-validate --profile full --baseline-ref <BASELINE>  # 只运行 core suite；默认每次最多 1 个新 batch，重复同一命令自动 resume，直到 complete=true
se-validate --profile release
```

`parameter/scoped/integration` 必须显式列出直接测试；只有纯参数、纯配置或纯结果数据且没有可执行逻辑变化时，`parameter --allow-no-tests` 才合法。验证报告必须记录所选等级和实际命令，不得声称未执行的等级已经通过。

`se-validate` 对 Git checkout 会按 `--baseline-ref...HEAD` 加未提交变化做 impact guard：一旦触及共享 runtime、Subject VM activation/config/storage/feedback-plasticity/policy-eligibility/checkpoint/random identity 等 FULL-required owner，`DOCS/PARAMETER/SCOPED/INTEGRATION` 必须直接拒绝，禁止用手工不断追加 pytest 文件替代 FULL。focused pytest 只用于定位和直接回归，不构成共享运行时的最终验证。

`FULL` 默认使用 bounded core slices：`se-validate --profile full` 向 `run_test_shards.py` 传 `--max-new-batches 2 --resume`。单次 slice 成功但 report 为 `complete=false` 时，`se-validate` 必须返回“resumable/incomplete”而不是宣称通过；重复同一命令直到同一 report 同时 `complete=true`、`passed=true`，才构成 FULL 通过。需要不同 slice 大小时可显式 `--max-new-batches N`，不得通过去掉 batch deadline 或改成裸全仓 pytest 规避。

## 3. 何时必须升级验证

以下变化至少使用 `INTEGRATION`：

- console entry、workspace 命令、study workflow renderer；
- 项目归档、证据包、补丁或配置身份工具；
- 多模块公共接口；
- active governance schema。

以下变化必须使用 `FULL`：

- `src/se/runtime` 的共享执行语义；
- checkpoint、entity identity、random-stream 或 config schema；
- 会使大量历史 fixture 失效的公共机制；
- promotion 分支整合多个探索提交且无法用受影响合同覆盖。

以下变化不应自动使用 `FULL`：

- 只调参数或 seed panel；
- 只新增一个 branch-local study/assessment；
- 结果为前置门失败且未改变共享代码；
- 只更新正式 fixture、决策协议和单轮说明；
- exploration snapshot 或项目外 evidence 打包。

## 4. 代码与科学档位

### `SCOPED-FIX`

使用 `DOCS` 或 `SCOPED`。适合小型文档、测试和局部修复。

### `STANDARD-CODE`

使用 `SCOPED` 或 `INTEGRATION`；只有触发共享运行时/身份边界时升级 `FULL`。

### `SCIENTIFIC-FREEZE`

要求完整执行预注册 source panel、证据完整性和正式 assessment，但**不自动要求 main 晋升、版本升级或全仓测试**。如果研究只改变 branch-local study/analysis，可使用 `PARAMETER` 或 `SCOPED`；若修改共享运行时，则按影响升级。

### `EXPLORATION-HANDOFF`

用于继续下一轮或交给本地运行：

1. 在干净、具名的探索分支上提交需要保留的工作；
2. 写 `se-workspace exploration-record`，该记录只是索引，不是提交载荷；
3. 跨机器继续、准备删除分支或需要保留多提交历史时，必须用 `scripts/package_exploration_snapshot.py` 生成含 self-contained Git bundle 的 snapshot；
4. 用 `scripts/restore_exploration_snapshot.py --snapshot <zip> --clone-to <dir>` 可恢复原 branch 和原 commit SHA；
5. cumulative patch 只用于最终树恢复，线性 format-patch 只用于重建提交语义；二者都不等于原对象历史；
6. 不改 main 版本、不写 CHANGELOG、不要求 release patch replay；
7. 最终回复不给 main merge/tag 命令。

### `RELEASE-HANDOFF`

只用于 `PROMOTE` 后的 main 版本交付：执行 `RELEASE` 验证、补丁重放、干净归档、哈希和 merge/tag 交接。

## 5. 探索记录和晋升

默认记录命令：

```bash
se-workspace exploration-record \
  --task-type PARAM-EXP \
  --title "[PARAM-EXP] scope: summary" \
  --disposition hold \
  --outcome negative-no-status-change \
  --reason "no authoritative status change; retain evidence for later comparison" \
  --evidence "$(se-workspace path result)/<bundle>.zip" \
  --validation-profile parameter
```

晋升时：

```bash
git switch main
git switch -c promote/<scope>
git cherry-pick -n <selected-commit...>
# 清理探索胶水并补正式合同；按职责形成一个或少量提交
git commit -m "[TYPE] scope: promote accepted change"
```

不得整体 merge 参数探索分支。晋升验证由最终改动影响范围决定，而不是沿用探索分支曾经执行过的最大测试。所有具名进度提交在晋升验证时还必须通过 progress/status commit-cohesion：当前状态与实质进度同 commit，禁止 status-only 追补；`[DOC-GOV]` 只用于真实文档治理。

多提交探索的 promotion 必须基于可访问的 Git 对象：优先从 exploration snapshot 的 bundle fetch 到权威 main checkout，再按记录顺序挑拣选定非 merge commits。含 merge 的分支默认先清理或重做；只有 release project archive 时不能使用旧 SHA 直接 cherry-pick。

Promotion 完成后，线性 exploration/promotion 历史默认使用 `se-exact-patch-replay pack` 生成 checksum 绑定的 patch series + replay script。恢复必须通过正常 `git switch -c`、`git am -k --3way`、逐 commit SHA/tree 校验和最终 `git merge --ff-only`，并验证 branch/main reflog；不得以 `update-ref` 导入 refs 代替正常 replay。旧 `se-promotion-handoff`/bundle 只用于历史兼容或 merge topology 归档。完整项目 handoff 包应内嵌本轮 replay payload，避免让操作员在多个散装 handoff 工件之间选择。分支清理遵守 `AGENTS.md` 的硬规则：只有单提交且该同一 commit 已进入 main 才允许删除，其他分支保留。
对会推进 main 的普通迭代，还必须额外导出独立 Exact Patch Replay 增量包并给出具体 `replay.py --dry-run`、正式 replay 与 verify 命令；完整项目 handoff 只作为灾难恢复，不得要求操作员删除现有仓库后重新解压来完成日常升级。

## 6. 用户本地长跑

短程机制、可达性、拒绝门和输出 schema 应优先在当前环境完成。需要更大 population、更多 seed 或更长 horizon 时，可以冻结本地运行配置与导入合同，由用户本地执行后上传结果。是否本地运行与是否进入 main、是否全量测试相互独立。

任何新的正式 user-local long run 在交付前必须同时通过以下执行合同检查：

1. frozen target 可由当前代码重新计算并验证 registry identity，source/dependency checksum 无漂移；
2. 非正式 smoke 明确记录 `formal_evidence=false`，且 smoke/formal 共用同一 target/runner identity；
3. synthetic assessment 同时覆盖 pass boundary 与至少一个 failure boundary，禁止看正式结果后改 gate；
4. workflow renderer 与 `LOCAL_RUN_COMMANDS.md` 使用同一真实 TARGET、project-external result root、assemble/assess/pack-final 路径；
5. shared source、branch/shard identity、canonical `status`、offline assessment 与轻量最终 bundle 均机器可校验；
6. 中断续跑必须有明确 checkpoint 合同：完成 shard 不重跑，未完成 shard 只从经 checksum/target/source identity 验证的注册 checkpoint 恢复；首个 checkpoint 前允许从 immutable shared source 确定性重启，不得把整 branch 重跑称为 checkpoint resume。

formal 完成后的权威回收顺序固定为 `status → assemble → offline assess → pack-final`。最终轻量包必须足以在不携带 raw runtime/checkpoint 的情况下重新做 canonical assessment；raw shard/checkpoint 只作为可选审计材料。

## 7. 测试 suite ownership

全面验证不再等同于执行全部历史研究测试。`FULL` 的权威集合是 `scripts/test_tiers.py` 分类出的 `core`；`research` 必须由对应 study/协议变更显式触发；`hardware` 由 RELEASE parity 触发。core pytest batch 还必须受硬 deadline 与 process-group cleanup 约束，禁止靠无限 heartbeat 等待卡死测试。详细合同见 `docs/TESTING.md`。
