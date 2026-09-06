# 工作流档位
本文档是**执行流程的唯一权威**：负责集成处置、验证等级、分支/promotion、探索记录、日常 patch replay、灾备 handoff 和本地长跑操作。科学推断规则见 `PROJECT_GOVERNANCE.md`；test tier/bounded FULL 细节见 `TESTING.md`。

## 1. 集成处置
| 处置 | 默认适用 | main 行为 |
|---|---|---|
| `HOLD` | 参数探索、竞争分支、尚未形成可晋升成果 | 不合并、不升 main、不写 CHANGELOG |
| `PROMOTE` | 重要证据、可复用机制/工具、真实修复、被选默认参数 | 从 main 新建 `promote/<scope>`，只接受选中的提交 |
| `ARCHIVE` | 方向终止但需保存证据/历史 | 不合并；保留外部 record/patch/snapshot |

`[PARAM-EXP]`、`[BRANCH-EXP]` 默认 `HOLD`。科学结果冻结与 main 晋升是两个独立动作。HOLD 阶段允许用轻量 `EXPLORATION` validation；只有决定 PROMOTE 后才支付 accepted impact 对应的最终验证。

## 2. 验证等级
| 等级 | 适用范围 | 必要验证 |
|---|---|---|
| `EXPLORATION` | 明确 HOLD 的 `branch-exp/` / `param-exp/`，尚未决定晋升 | `git diff --check` + 显式 focused tests；无可执行改动可 `--allow-no-tests` |
| `DOCS` | 纯活动文档/治理 | 文档治理、版本一致性 |
| `PARAMETER` | 参数、study、analysis、fixture；共享 runtime 不变 | 明确的 study/analysis tests |
| `SCOPED` | 局部代码/CLI，影响边界清晰 | 直接 tests + 文档/版本合同 |
| `INTEGRATION` | 跨模块接口、workspace、公共工具/CLI、active governance schema | 直接 tests + 受影响集成合同 |
| `FULL` | shared runtime、checkpoint/config/random/identity、Subject VM shared semantics | bounded `core` FULL；研究测试另按 study 显式运行 |
| `RELEASE` | 正式发布/分发 | FULL + parity/distribution/portable docs |

标准入口：

```bash
se-validate --profile exploration --baseline-ref <BASELINE> --test <focused_test.py>
se-validate --profile docs --baseline-ref <BASELINE>
se-validate --profile parameter --baseline-ref <BASELINE> --test <test.py>
se-validate --profile scoped --baseline-ref <BASELINE> --test <test.py>
se-validate --profile integration --baseline-ref <BASELINE> --test <test.py>
se-validate --profile full --baseline-ref <BASELINE>
se-validate --profile release --baseline-ref <BASELINE>
```

正常 repo-source Python 执行统一经 `./scripts/se-python`；该入口显式绑定当前 Git worktree 的 `src/` 与 repo root，避免 connector 新 shell 丢失 conda 激活或 shared editable install 指向另一个 worktree。验证 editable/install 本身时必须使用 clean mode 或验证工具自己的空 `PYTHONPATH` subprocess，不能用 source binding 伪造成功。

`se-validate` 的 impact guard 会阻止 **accepted/promotion** shared-runtime 变更降级到 `SCOPED/INTEGRATION`。`EXPLORATION` 是唯一例外，但它由工具强制限制在 `branch-exp/` / `param-exp/`，并拒绝 canonical `state/`、`PROJECT_STATUS`、版本和 authority 变更；它只回答“当前分支是否足以继续探索”，不回答“是否足以进入 main”。PROMOTE 时必须从 canonical `main` 重新按真实 impact 执行 `SCOPED / INTEGRATION / FULL`。

### 2.1 风险驱动与禁止机械叠加

一个 work unit 只选择**一个最终 authority profile**。不要机械执行 `focused pytest → governance → PARAMETER → DOCS → 203项 state tests` 这种叠加链：

- focused pytest 是开发定位工具；若同一测试已包含在最终 profile 且代码没有再变化，不要求为了“仪式完整”重复跑；
- 普通 `state/*.json` / active source 数据更新只需 `se-workspace governance check` 加该 work unit 的最终 profile；`tests/test_state_governance.py` 全量回归只在治理实现、registry schema/current-state contract 或这些测试本身改变时运行；
- `DOCS` 只服务纯文档/治理单元，不在一个已经由 `FULL` 覆盖的 shared-engineering unit 前后机械再跑；
- source-first review、prereg、result closeout、study-local mechanical preflight若不改 shared runtime，使用 `PARAMETER`（有可执行 apparatus 时给显式 test；纯数据可安全 `--allow-no-tests`）或纯文档时 `DOCS`，不因“准备 commit”升级验证；
- accepted shared runtime/checkpoint/config/random/identity 仍由 `FULL` 验收；风险放宽发生在探索/checkpoint阶段，不发生在 canonical promotion 门。

FULL 如何分 batch、resume、complete 判定只由 `docs/TESTING.md` 定义。

## 3. 分支与提交
任务前缀：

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

accepted lineage 的实质进度提交必须与 `docs/PROJECT_STATUS.md` 同 commit；验证器会检查 commit cohesion。明确 HOLD 的 `[BRANCH-EXP]` / `[PARAM-EXP]` 不修改 canonical status/state，由 exploration record 承担分支历史。

### 3.0 提交类型按 primary effect 分类
提交类型描述**本 commit 的主要效果**，不是当前分支、历史研究阶段或“正在研究 Subject”这一宽泛事实。project-local 执行清单见 `.agents/skills/subjectevolution-git/SKILL.md`。

| 类型 | 应使用 | 不应滥用 |
|---|---|---|
| `[MAIN-EXP]` | mainline source-first review、prereg、execution、result、qualification | 不因实验对象是 SubjectVM 就改成 `[EVOLVE-SUBJECT]` |
| `[EVOLVE-SUBJECT]` | 已准入且真正改变 Subject/genome/heredity/SubjectVM/evolution semantics 的实现 | 普通 review、结果记录、probe 审计 |
| `[EVOLVE-ENV]` | 已准入且真正改变 evolutionary environment/world semantics 的实现 | 仅调整 study fixture 或记录环境实验 |
| `[ENGINEERING]` | 保持科学模型语义的 runtime/tool/checkpoint/workspace 修复或基础设施 | 新的认知/遗传/环境机制本身 |
| `[PARAM-EXP]` | 参数探索 | mainline 结论 |
| `[BRANCH-EXP]` | 竞争/替代探索分支 | mainline 直接推进 |
| `[DOC-GOV]` | 文档、状态、workflow、authority 治理 | 普通科学进展补记 |
| `[RELEASE]` | 发布/分发 | 研发进展 |

标题 scope 使用当前稳定层级，例如 `heredity`、`knowledge`、`cognition`、`selection`、`environment`、`checkpoint`、`runtime`、`workspace`、`governance`。`subject-nn` 不再作为默认 catch-all；`d1z`、`SGxx`、`PRED-*`、`E6` 等历史标签只有在 commit 确实操作对应历史 frozen family 时才进入标题。

### 3.1 新 study 命名 cutover
现有 `d1[a-z]_*`、`d1z_*`、`SGxx` 等 study path 属于历史/冻结 identity，**不做批量重命名**。新的独立 study family 不再继承已耗尽的阶段前缀，默认使用：

```text
studies/<domain>_<descriptive_slug>_vN/
```

例如 `studies/heredity_fixed_locus_recombination_kernel_v1/`。只有继续扩展同一个已存在历史 family、且 path identity 本身属于兼容合同的情况下才允许沿用 legacy prefix。新路径不得为了“看起来连续”机械添加 `d1z_`。

### 3.2 Branch name lifecycle
新 work unit 的 branch prefix 必须匹配其 workflow 类型，slug 描述当前稳定 domain/task，不得把早期研究阶段名当永久主线名继续跨主题累积。若一个历史 branch 已承载大量已接受 history 且名称失真，禁止为“整洁”原地重写/删除；应先做独立 lineage audit，再从 canonical `main` checkpoint 建立正确命名的下一 work-unit branch。

对 `main-exp/`、`evolve-subject/`、`evolve-env/`、`engineering/`、`docs/` 这些 **accepted work branch**，`main` 必须始终是当前 HEAD 的祖先，且 `main..HEAD` 的未 checkpoint 提交数 **hard budget=12**。12 是最大债务而不是目标值；一个完整 work unit 一旦关闭，应尽早 checkpoint。超过 12、或 accepted branch 已与 `main` 分叉，必须先停止新的实质进度并处理 lineage，不得继续累积。`branch-exp/`、`param-exp/` 属 HOLD/ARCHIVE 语义，不受该预算驱动进入 main。

### 3.2.1 实验树节点与探索支线
Git branch 不是科学树；parent/child 由 registry 拥有。每个重要节点有自己的 source/study；同一 parent 下的互斥方案分别进 `branch-exp/` / `param-exp/`，不得在一个 accepted branch 上轮流覆盖。

恢复只读 global roots → `experiment_tree_navigation.active_path/context_docs` → active source；sibling 仅在比较时读 `exploration_refs`。HOLD 旁支由 exploration record/snapshot 保存，branch 名不得反向定义 science。

### 3.2.2 Worktree lifecycle
Git **branch 是默认隔离机制**；串行研究/工程/探索不得为每个 branch 新建一个 `SubjectEvolution-*` 目录。正常长期布局只保留 `~/projects/SubjectEvolution` 一个源码 checkout，`~/projects/SubjectEvolution-results` 只作为外置结果目录。

额外 Git worktree 只允许用于确实需要同时保持多个 live checkout 的长跑、临时 clean-main `ff-only` 或明确恢复/审计；默认放在 `/tmp/subjectevolution-*`，不得在 `~/projects/` 形成永久 sibling checkout 集合。worktree 的存在必须对应一个当前仍有效的具体用途。

用途结束后，必须先保护剩余 WIP，再 `git worktree remove` + `git worktree prune`；已 clean 且 HEAD 已包含于 `main` 的历史 worktree 不得无理由带入下一 work unit。仅为持有 `main` 做 `git merge --ff-only` 的临时 worktree 在 checkpoint 验证后立即删除。具体每轮 census/cleanup 清单见 `.agents/skills/subjectevolution-git/SKILL.md`。

### 3.3 Engineering version progression
项目版本不是每个 Git commit 的流水号，而是**accepted engineering/promotion unit** 的工程 epoch：

- 只要该晋升单元改变共享/操作工程表面（至少 `src/` 或 `scripts/`），就必须相对其 main baseline 推进项目版本；
- 同一晋升单元即使为了审查拆成多个 engineering commit，也只推进一次版本；
- 纯文档、冻结结果回收、只改 study-local 数据/target 而没有共享工程变化，不因为 commit 数量自动 bump；
- 当前工程线沿用既有 `0.x.0` 次版本推进习惯；
- `se-validate --baseline-ref ...` 会比较 baseline/current version 与工程影响路径；有工程变化但版本未前进时直接失败。

`docs/迭代/` 文件名不再承担“当前版本只有一个设计文档”的隐式数据库职责；长期方向文档由 `docs/alignment/` + machine manifest 管理，项目 archive 也不得按版本前缀删除仍受 Git 管理的活动设计。

### 3.4 HOLD / ARCHIVE
探索分支不得整体 merge 到 main。需要保留时：

```bash
se-workspace exploration-record \
  --task-type <TYPE> \
  --title "<typed title>" \
  --disposition hold \
  --outcome <outcome> \
  --reason "<reason>"
```

跨机器继续或保存多提交历史时，使用 `scripts/package_exploration_snapshot.py`；snapshot 是探索历史载荷，不是 release。

### 3.5 PROMOTE
从当前 main 新建 promotion 分支，只挑选被接受的职责：

```bash
git switch main
git switch -c promote/<scope>
git cherry-pick -n <selected-commit...>
# 按最终职责整理为一个或少量提交
git commit -m "[TYPE] scope: promote accepted change"
```

不得整体 merge 参数/失败探索历史。promotion 通过对应验证后，main 只允许 `git merge --ff-only promote/<scope>`。

### 3.6 LINEAGE CHECKPOINT
`LINEAGE CHECKPOINT` 不是 exploration promotion 的替代品，只用于已经形成**单一 accepted integration lineage** 的小额日常 checkpoint，或经过独立审计的一次性历史债务恢复。允许 `ff-only` 保留原 SHA 的必要条件全部满足才可执行：

1. `main` 是候选 HEAD 的严格祖先，`main..HEAD` 无 merge commit；
2. 区间内没有 `[BRANCH-EXP]`、`[PARAM-EXP]` 或已登记 HOLD/ARCHIVE 的提交；
3. worktree clean，当前 machine governance 通过，且候选 tip 已完成其影响等级要求的验证；
4. 若区间含历史治理违规，必须先把 exact commit 与处置写入 `docs/history/`，不得通过 rebase/squash 改写来源；
5. checkpoint 只能用 `git merge --ff-only <accepted-branch>` 推进 `main`，禁止为整洁重写 accepted provenance。

历史债务恢复完成后，下一 work unit 必须从新的 canonical `main` 建立正确类型/领域 branch。日常 accepted-lineage drift 由 12-commit hard budget 阻止再次无界增长。2026-09-02 的一次性恢复记录见 `docs/history/GIT_LINEAGE_CHECKPOINT_2026-09-02.md`。

### 3.7 分支删除
自动化只允许删除：**相对其基线恰好一个提交，且该同一 commit 已经是 main 祖先**的分支。任何多提交、未合并、HOLD/ARCHIVE、或仅被不同 SHA promotion 重做的分支都保留。

## 4. Exact Patch Replay 与日常同步
Exact Patch Replay v1 用正常 `git format-patch` / `git am` / `git merge --ff-only` 恢复线性 exploration/promotion history，并校验 commit SHA/tree/reflog。包内部可含 `replay.py`，但**操作员日常入口不是直接调用它**。

### 4.1 操作员唯一日常入口
本地已有仓库时，统一使用：

```bash
se-workspace patch replay --project . --dry-run

se-workspace patch replay \
  --project . \
  --report "$(se-workspace path result)/subject_evolution_patch_replay_report.json"
```

默认终端输出保持简明；详细 manifest/checksum/reflog 结构只写入 `--report`（或显式 `--json`），正常形态类似：

```text
DRY-RUN OK: 14dd8e3 -> 1e0556a via 1 package(s)
  14dd8e3 -> 1e0556a  SubjectEvolution_14dd8e3_to_1e0556a_exact_patch_replay_v1.zip
OK: exact replay 14dd8e3 -> 1e0556a via 1 package(s)
```

重复正式命令直到兼容 chain 全部应用。不得在聊天中另造 `PATCH_DIR`、手工解压 replay 包后逐个调用 `replay.py`，也不得要求删除现有项目再解压完整包完成日常升级。

`se-workspace patch replay` 必须从已配置 patch 目录自动发现唯一兼容 chain；如果存在多条歧义链，应拒绝而不是猜测。

### 4.2 每轮 main 前进时的交付
必须同时提供：

1. **独立增量 Exact Patch Replay 工件**：供已有仓库通过上述 `se-workspace patch replay` 更新；
2. **完整项目灾难恢复 ZIP**：tracked worktree + 真实完整 `.git`，只用于新环境、仓库损坏或操作员主动灾备恢复；必须由 `scripts/package_disaster_recovery_archive.py` 生成，不得用手工 zip 或无 `.git` 的 source snapshot 冒充；
3. validation/delivery report 与 SHA manifest。

标准灾备打包入口：

```bash
./scripts/se-python scripts/package_disaster_recovery_archive.py \
  --project . \
  --output <SubjectEvolution_vNNN_full_git.zip>
```

灾备 ZIP 内部 root 使用 release identity 而不是机械去掉全部语义版本点：例如 project version `0.197.0` 必须映射到 `SubjectEvolution_v0197_full_git`，不能变成 `v01970`；非零 patch 使用 `pN` 后缀避免身份碰撞。

`scripts/package_project_archive.py` 只生成 portable **source snapshot**（明确不含 `.git`），不满足本节的灾难恢复交付合同。完整灾备包也不得代替日常增量 patch。

### 4.3 Exact Replay 验收
打包侧必须在 fresh baseline 独立确认：first dry-run 只识别预期 pending chain，normal `git am` 产生 branch reflog，main 只 FF，second dry-run 已应用，worktree clean，且 `git fsck --full --no-dangling` 通过。这些是打包/验收实现细节，不要求操作员逐条手工执行。

## 5. 探索与灾备历史
线性 history 使用 Exact Patch Replay；含 merge topology 的探索历史不得伪装为线性 replay，应保留 Git bundle/snapshot，promotion 时清理为可审查的线性接受序列。

portable exploration snapshot 应保存 branch/head、commit graph、bundle、必要的 format-patch/cumulative patch 和 checksum；exploration record 只负责索引，不是历史载荷。

## 6. 用户本地长跑
大 population、多 seed、长 horizon 可以交由操作员本地执行。交付前必须冻结 target/registry/source identity、checkpoint/resume、project-external result root、canonical `status → assemble → offline assess → pack-final`、smoke `formal_evidence=false` 与结果后不得改 gate/seed/horizon 的约束；`--max-workers` 只作 execution metadata。formal 回收的轻量 bundle 必须足以重做 canonical assessment，raw runtime/checkpoint 可只作额外审计。

## 7. 测试 ownership
`FULL` 不等于运行所有历史研究测试。测试分层、batch 大小、deadline、bounded slices、resume report、exact-replay file isolation 等全部由 `docs/TESTING.md` 维护；本文件不复制这些参数。
