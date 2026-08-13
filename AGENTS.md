# AGENTS.md

本文档适用于本仓库中的所有自动化修改和人工辅助修改。它只规定跨任务长期有效的仓库规则；具体的验证、打包和交付深度由 `docs/WORKFLOW_PROFILES.md` 规定。

## 1. 基线与任务身份

1. 只能使用用户明确指定的项目压缩包或 checkout 作为唯一代码基线。
2. 不得重放旧补丁、复用早期工作树，也不得凭记忆重建缺失代码。
3. 修改前必须声明且只能声明一个 Git 标题：

```text
[TYPE] scope: imperative summary
```

允许的任务类型：

- `[MAIN-EXP]`：已获授权的主线科学实验；
- `[BRANCH-EXP]`：竞争方案或替代方案实验；
- `[PARAM-EXP]`：代码参数探索或参数扫描；
- `[EVOLVE-ENV]`：环境、底物、生态或持续压力相关的演化代码；
- `[EVOLVE-SUBJECT]`：主体能力、主体图、遗传、发育、继承或成本相关的演化代码；
- `[ENGINEERING]`：运行时、性能、测试、打包、工具或重构；
- `[DOC-GOV]`：文档结构、治理规则或任务树维护；
- `[RELEASE]`：仅进行发布组装。

`[BRANCH-EXP]` 必须使用额外 Git 分支。`[PARAM-EXP]` 通常也必须使用额外分支，且不得无声改写已冻结的主线协议。修改环境或主体可演化能力的代码，不得只标记为普通实验。

## 2. 集成处置与验证等级

开始验证或生成交付物前，必须分别选择：

1. **集成处置**：`HOLD`、`PROMOTE` 或 `ARCHIVE`；
2. **验证等级**：`DOCS`、`PARAMETER`、`SCOPED`、`INTEGRATION`、`FULL` 或 `RELEASE`。

二者相互独立。运行了正式实验、生成了结果包或创建了分支，不等于必须进入 main，也不等于必须执行完整测试。

默认规则：

- `[PARAM-EXP]` 与 `[BRANCH-EXP]` 默认处置为 `HOLD`；
- 没有新增重要证据、可复用机制、审计工具、被选中的默认参数或关闭活动问题时，不得整体合并探索分支；
- `HOLD` 可以生成项目外结果包、探索记录和 branch snapshot，但不得自动升级 main 版本、写入 CHANGELOG、给 merge/tag 命令或执行 `RELEASE` 验证；
- `PROMOTE` 必须从 main 新建 `promote/<scope>`，挑拣或干净重做被选中的提交，不得整体合并探索历史；
- `ARCHIVE` 表示结果和代码只保留在项目外证据、patch 或 snapshot 中；
- 验证等级只由变更影响范围决定。参数、配置、study 定义或局部分析变化通常使用 `PARAMETER` 或 `SCOPED`，不得仅因轮次编号增加而运行 `FULL`。

具体规则和命令由 `docs/WORKFLOW_PROFILES.md` 规定。修改 console entry、依赖、包结构或 `pyproject.toml` 时，仍必须执行所选等级规定的环境同步步骤。

**验证降级硬门**：shared runtime、checkpoint/config、random/identity、Subject VM activation/storage/feedback-plasticity/policy-decision eligibility 等 FULL-required owner 发生变化时，最终验证必须使用 `FULL`。允许先跑少量 focused pytest 定位问题，但禁止通过不断扩大手工 pytest 文件列表来替代 FULL。`se-validate` 必须按 `--baseline-ref` 自动拒绝这种降级。FULL 在外层执行窗口受限环境中必须使用 bounded core slice + `--resume`；单次 `complete=false` checkpoint 不得声称 FULL 已通过。

## 3. Git 交接合同

每次最终回复都必须给出与集成处置和验证等级相符的具体 Git 命令。分支名和精确提交标题始终必须提供。

- `HOLD`：只给继续分支、提交、探索记录和可选 snapshot 命令；不得给 main merge、tag 或版本发布命令。
- `ARCHIVE`：给证据/patch 归档命令；是否删除本地分支由操作员决定。
- `PROMOTE`：从 main 建立 `promote/<scope>`，使用 `git cherry-pick -n <selected-commit...>` 或干净重做，再形成一个或少量按最终职责组织的提交；只有 promotion 分支通过对应验证后才给 merge/tag 命令。

探索分支上的多个试验性提交不是 main 历史。不得以 fast-forward 或普通 merge 把整个参数探索、失败尝试或临时诊断链导入 main。

**进度提交与状态原子性硬规则**：`[MAIN-EXP]`、`[BRANCH-EXP]`、`[PARAM-EXP]`、`[EVOLVE-ENV]`、`[EVOLVE-SUBJECT]`、`[ENGINEERING]`、`[DOC-GOV]` 的实质进度提交必须在同一 commit 同步 `docs/PROJECT_STATUS.md`。禁止之后再用独立 status-only commit 补记进度；`[DOC-GOV]` 只用于真正的文档结构/权威/治理调整，不能作为普通项目进度的状态补丁。`se-validate` 必须对 `baseline..HEAD` 执行该 commit-cohesion 检查。

Git 工件职责必须区分：

- 完整项目 handoff archive 可以包含 `.git`，用于直接继续当前正式 main 和仍需保留的本地分支。
- **线性 exploration/promotion 历史的默认跨机器恢复协议是 `Exact Patch Replay v1`**：每个 commit 使用 `git format-patch -k --binary --full-index`，manifest 绑定 baseline、原 commit/tree、author/committer 时间与 patch SHA；恢复脚本使用正常的 `git switch -c`、`git am -k --3way` 和 `git merge --ff-only`，每步必须重建出原 commit SHA，否则在 main 移动前失败。
- Exact Patch Replay 必须验证 `git log <branch>`、`git reflog <branch>` 与 `git reflog main`；branch commit 的 reflog 必须来自正常 `git am`，不能只验证 ref 指向。
- replay 中途失败时不得删除已经生成的 branch。若 branch 是目标历史的精确前缀且每个已有 commit 都有正常 `am:` reflog，则下次从下一 patch 继续；若旧工具留下“正确 HEAD 但无 commit replay reflog”的 ref-only branch，必须先**改名保留**为 `*.legacy-ref-only-<sha>`，再用原分支名正常 replay，禁止删除后重建来掩盖历史。
- **分支删除硬规则**：自动化或代理只允许删除“相对其基线恰好一个提交，且该同一 commit 已经是 `main` 祖先”的分支。多提交分支、未合并分支、HOLD/ARCHIVE 分支、以及仅被不同 SHA 的 promotion 重新实现过的 exploration 分支一律不得删除。Exact Patch Replay 默认不自动删除任何分支。
- promotion manifest 必须明确列出每个 promotion commit，以及按 exact tree 对应的 exploration commit。被正式接受的 design/preregister 提交也必须出现在 promotion 序列中，不能留给操作员逐分支猜测是否需要 merge。
- 含 merge commit 的历史不能由 Exact Patch Replay v1 伪装成线性历史；必须保留 Git bundle/snapshot 做归档，并在 promotion 上清理/重做为可审查的线性接受序列，或升级未来明确支持 merge topology 的 replay 协议。
- **日常增量交付硬规则**：凡本轮使 `main` 前进或需要操作员同步源码，必须在完整灾难恢复包之外提供独立 Exact Patch Replay patchset（逐提交 patches + `REPLAY_MANIFEST.json` + 自包含 `replay.py`/`replay.sh`），并在最终回复给出基于既有本地仓库的 `--dry-run`、正式 apply/replay、结果 verify 具体命令。完整包只用于新环境、仓库损坏或操作员主动选择的灾难恢复。

portable handoff 必须来自干净、具名的 Git 分支，并验证 baseline 是 HEAD 祖先；未提交工作树不得仅靠 manifest 中的 HEAD 冒充已封缄状态。

分支前缀：

| 类型 | 分支前缀 |
|---|---|
| `[MAIN-EXP]` | `main-exp/` |
| `[BRANCH-EXP]` | `branch-exp/` |
| `[PARAM-EXP]` | `param-exp/` |
| `[EVOLVE-ENV]` | `evolve-env/` |
| `[EVOLVE-SUBJECT]` | `evolve-subject/` |
| `[ENGINEERING]` | `engineering/` |
| `[DOC-GOV]` | `docs/` |
| `[RELEASE]` | `release/` |

交付补丁时不得只写裸文件名。补丁目录由 `se-workspace` 管理。包含该命令的版本应使用：

```bash
git apply --index "$(se-workspace path patch)/<actual-patch-name>"
```

操作员已经配置目录时，不得再次输出新的 `PATCH_DIR=...` 赋值。不得提供破坏性 reset、强制 checkout 或假定远端状态的 pull 命令。

本节是新聊天中 Git 命令格式的长期权威规则；只要先读取本文件，就无需用户重复提醒。


## 4. 探索记录与晋升门

`HOLD` 或 `ARCHIVE` 分支必须在项目外记录：baseline、branch/head、完整 branch commit 列表、证据文件 checksum、结果处置、推荐晋升提交和后续验证等级。标准命令为：

```bash
se-workspace exploration-record \
  --task-type PARAM-EXP \
  --title "<typed title>" \
  --disposition hold \
  --outcome no-new-evidence \
  --reason "<why this does not enter main>"
```

记录保存在已配置 result 目录下的 `exploration-records/`，不进入项目树。需要给下一轮继续使用时，使用 `scripts/package_exploration_snapshot.py`；snapshot 保留 main 版本号并嵌入 branch/head 身份，不构成 release。

只有至少满足一项时才可 `PROMOTE`：

- 新增可复用机制、审计工具或共享工程能力；
- 新证据改变权威科学状态、关闭/打开活动问题或推翻当前决策；
- 参数被正式选为默认值或冻结协议；
- 修复真实产品、兼容、数据完整性或治理缺陷。

重复失败、无状态变化的负结果、未选中的参数点和只服务一次运行的胶水代码，默认不晋升。

## 5. 类型化任务进度树

`docs/PROJECT_STATUS.md` 必须分别维护以下分支：

- `[MAIN-EXP]`；
- `[BRANCH-EXP]`；
- `[PARAM-EXP]`；
- `[EVOLVE-ENV]`；
- `[EVOLVE-SUBJECT]`；
- `[ENGINEERING]`；
- `[DOC-GOV]`。

每个活动项必须使用 `NEXT`、`ACTIVE`、`BLOCKED`、`PARKED`、`FROZEN` 或 `DONE`。测试、打包和工作区工具不得混入科学主线。

## 6. 文档落点

不得把暂定结果或预期结果写入长期有效的活动文档。

| 内容 | 必须写入的位置 |
|---|---|
| 项目使命与解释边界 | `docs/PROJECT_CHARTER.md` |
| 长期流程与推断规则 | `docs/PROJECT_GOVERNANCE.md` 与本文件 |
| 当前结构合同 | `docs/ARCHITECTURE.md` |
| 当前 Subject Graph VM 机制合同 | `docs/PARTITIONED_SUBJECT_GRAPH_VM.md` 与 `protocols/decisions/` |
| 思维链、ThoughtEvent 与语言认知设计边界 | `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md` |
| 当前类型化任务树 | `docs/PROJECT_STATUS.md` |
| 当前尚未解决的科学问题 | `docs/SCIENTIFIC_ISSUES.md` |
| 已冻结且已验证的结果 | `docs/results/` |
| 当前迭代设计与工作记录 | `docs/迭代/` |
| 已交付版本变更 | `docs/CHANGELOG.md` |
| 可执行实验身份 | `protocols/decisions/` 与 `studies/*/workflow.toml` |

`PROJECT_CHARTER.md`、`PROJECT_GOVERNANCE.md`、`ARCHITECTURE.md` 和 `PARTITIONED_SUBJECT_GRAPH_VM.md` 不是版本日志。`SCIENTIFIC_ISSUES.md` 只保留未解决问题，`PROJECT_STATUS.md` 只描述当前状态。冻结结果只在 `docs/results/` 汇总一次，不得复制到多份活动文档。

## 7. 科学治理

- 不得预设奖励，也不得给 Objective-Fact 坐标赋固定价值。
- 机制必须有明确成本、消融和共享 checkpoint 对照。
- 普通重复单位是独立 source checkpoint；同一 source 内的实体、窗口、事件、坐标和 tick 不是额外独立样本。
- 必须区分：操纵失败、支持不足、身份或导出失败，以及真实的小效应或路径依赖效应。
- 看到结果后不得放宽阈值、延长暴露、挑选 seed 或修改 horizon；确需修改时必须另立类型化协议。
- 没有单独合同和更强的重复证据，不得授权自动 keep/revert、learned weight、永久 retention 或主体性结论。
- **先构建、后资格**：主体能力或环境机制尚未完成时，不得用连续参数审计、资格门或指标报告替代实现。此阶段只允许为真实代码缺陷做局部诊断，或建设后续机制共用的审计基础设施；正式资格必须等待预先定义的机制阶段门。
- 环境多元性不等于资源种类数量。环境构建必须同时考虑同一资源在空间、时间、尺度、迁移、局部可达性以及与 terrain、signal、hazard 等物理层的分布差异。四个通道或一次期末快照本身不构成多元证据。
- 禁止根据 alive、谱系比例、单一资源库存或单一采集通道的结果，闭环调高/调低某一种资源来“保护多元性”。环境机制必须保持 entity/lineage/group feedback-free；需要改变供给时，应另立 `[EVOLVE-ENV]` 机制合同并同时检查跨资源与时空影响，不得把目标谱系比例写入环境。
- 审计工具的职责是验证已建机制的身份、守恒、成本、消融和阶段门，不能成为无限追加审计轮次的理由。若审计未改变活动问题且机制仍缺失，应停止审计并返回能力或环境构建。
- 大规模长 tick 正式面板可以交由操作员本地运行，但交付前必须具备冻结 registry、独立 shard 身份、正式 checkpoint 续跑、canonical status/assemble、离线 assessment 与轻量结果回收包。当前环境中的部分分支、空日志或未封缄目录不得称为正式结果，也不得因本地运行便利而放宽科学门。

## 8. 中文权威与术语规则

中文是活动规范文档的权威解释语言。代码标识、文件名、CLI、协议字段、枚举值、任务类型标签和数学符号保持原文。

首次出现可能有多义性的英文技术词时，应给出中文含义；后续可保留稳定英文标识。不得在同一活动文档中用不同中文词指代同一合同概念。历史快照可保留原文，但必须明确标记为非规范文档。

## 9. 聊天与交付物报告

聊天中只直接报告仍然存在的真实非 GPU 错误。详细验证日志写入所选工作流的证据文件。面向用户的说明应以项目代码、实验设计、数据和结论为中心，不展开例行通过项。
