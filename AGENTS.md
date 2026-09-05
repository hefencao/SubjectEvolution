# AGENTS.md

本文档适用于本仓库中的所有自动化修改和人工辅助修改。它只承担**仓库入口与最低不可绕过规则**；具体科学治理、执行流程、测试合同和当前状态必须读取各自权威文档，不在这里复制。

## 1. 唯一基线与任务身份

1. 只能使用用户明确指定的项目压缩包或 checkout 作为唯一代码基线；不得混入旧工作树、旧补丁目录或模型记忆代码。
2. 修改前必须声明一个且仅一个 Git 标题：

```text
[TYPE] scope: imperative summary
```

允许的类型：`[MAIN-EXP]`、`[BRANCH-EXP]`、`[PARAM-EXP]`、`[EVOLVE-ENV]`、`[EVOLVE-SUBJECT]`、`[ENGINEERING]`、`[DOC-GOV]`、`[RELEASE]`。

`[BRANCH-EXP]` 必须使用额外 Git 分支；`[PARAM-EXP]` 默认也使用探索分支。分支、晋升和交付细节只由 `docs/WORKFLOW_PROFILES.md` 规定。

### 1.1 项目 Skill 路由

本仓库把长期重复的**执行方法**放入 project-local Skill，避免每轮依赖聊天记忆；Skill 不是科学事实或 machine state 的第二 owner。

- 任何实质修改/提交前读取 `.agents/skills/subjectevolution-git/SKILL.md`；
- 修改 `docs/`、`state/`、authority、active source 时再读取 `.agents/skills/subjectevolution-docs/SKILL.md`；
- 创建/继续 study、执行实验、长跑、resume、validation 时再读取 `.agents/skills/subjectevolution-experiments/SKILL.md`。
- 扩展大型源码/活动文档、或遇到 file-length/package-architecture 门时读取 `.agents/skills/subjectevolution-size-governance/SKILL.md`；行数阈值只由中央 policy 拥有。
- 任何 repo-local Python、pytest、study、script、validation 或 ad-hoc analysis 执行前读取 `.agents/skills/subjectevolution-python/SKILL.md`；默认入口固定为 `./scripts/se-python`，禁止依赖跨调用保留的 `conda activate`、裸 `python` 或临时 `PYTHONPATH`。

若 Skill 与 `AGENTS.md`、machine registry 或其引用的唯一 authority 冲突，以后者为准，并在当前治理单元修正 Skill，不能静默选择较方便的一份。

## 2. 开始工作前的权威读取顺序

每轮先恢复**机器状态**，再读长文档；不得只凭最近 handoff/聊天/单份 Markdown 重建项目状态：

1. `state/governance_manifest.json`；
2. `state/capability_registry.json`；
3. `state/experiment_registry.json`；
4. `state/hypothesis_ledger.json`；
5. `state/decision_ledger.json`；
6. `state/evidence_ledger.json`；
7. 再按 manifest 的 `authority_order` **逐路径**读取长期 owner；其中 `alignment_authority.always_read + active_read` 是跨迭代方向硬锚点，不得用“已读 state/PROJECT_STATUS”代替；
8. 从 `state/experiment_registry.json` 与 manifest `experiment_tree_navigation` 解析当前 active experiment 的 `parent/ancestor active_path`、`context_docs`、具体 `source_doc` 与活动 `exploration_refs`；只读会改变当前决策的祖先/旁支，不把整个历史树机械提升成同等 authority；
9. 执行相关任务再读 `docs/WORKFLOW_PROFILES.md` 与 `docs/TESTING.md`；
10. 已冻结数值/结论只查 `docs/results/`，不要从活动文档反推历史结果。

可先运行 `se-workspace governance status --project .` 快速查看当前/下一状态；正式修改前必须确保 `se-workspace governance check --project .` 能解释当前机器状态，不能用 CLI 摘要代替读取 registry 本体。

文档职责的唯一权威矩阵见 `docs/PROJECT_GOVERNANCE.md` 的“文档权威”章节。

## 3. 进度提交原子性

会进入 canonical accepted lineage 的 `[MAIN-EXP]`、`[EVOLVE-ENV]`、`[EVOLVE-SUBJECT]`、`[ENGINEERING]`、`[DOC-GOV]` 实质进度提交，必须在**同一 commit**同步 `docs/PROJECT_STATUS.md`。禁止之后用 status-only commit 补记。

明确 `HOLD` 的 `[BRANCH-EXP]` / `[PARAM-EXP]` 是例外：探索期间**不得为了记录分支进度而修改 canonical `state/` 或 `docs/PROJECT_STATUS.md`**；分支事实留在 branch-local study/notes，关闭时用 exploration record。只有被选中 PROMOTE 的职责才在 promotion commit 原子更新 canonical status/state。

`[DOC-GOV]` 只用于真实的文档结构、权威或治理调整，不能作为普通项目进度的补丁标签。

## 4. 不得绕过的科学边界

详细规则只在 `docs/PROJECT_GOVERNANCE.md`；本文件仅保留入口级硬门：

- 不得给 Objective-Fact 坐标预设固定价值或 designer reward；
- 探针/oracle/select 可以用于 observer 或验证 select 后的链路，但不得把探针答案送入正在验证的主体能力；
- **先构建、后资格**：缺机制时不得用连续审计、阈值或 selector 代替实现；
- 环境多元性不等于资源种类数量；不得根据 alive、谱系比例、单一资源库存闭环调资源，也不得把目标谱系比例写入环境；
- 审计工具不能成为无限追加审计轮次的理由；第二次同类 negative 后必须回到能力/owner/可识别性审查；
- 大规模长 tick 正式面板可以交由操作员本地运行，但正式 target、resume、assemble、assessment 和结果回收合同必须先冻结。

## 5. 工作流与测试只引用，不复制

- 集成处置 `HOLD / PROMOTE / ARCHIVE`、验证等级、分支前缀、promotion、探索记录、灾备与日常 patch replay：**只看 `docs/WORKFLOW_PROFILES.md`**。
- `core / research / hardware`、bounded FULL、batch deadline、resume：**只看 `docs/TESTING.md`**。
- accepted shared runtime 是否必须 FULL 由 `se-validate --baseline-ref` 的 impact guard 执行；明确 HOLD 的 `branch-exp/` / `param-exp/` 可使用 branch-gated `exploration` profile 做继续探索所需的 focused validation，但该结果**不能**作为 promotion 验收；不得用不断扩大的手工 pytest 列表替代最终 promotion 所需 profile。

日常本地源码同步的操作员入口固定为 `se-workspace patch replay`，具体命令只写在 `docs/WORKFLOW_PROFILES.md`，本文件不再维护第二份命令副本。

## 6. 文档与语言

不得把暂定结果、预期结果或单轮运行日志写入长期架构/治理文档。当前状态、开放问题、冻结结果、迭代设计必须分别写入各自 owner；禁止为了“方便”复制同一结论全文到多份活动文档。

中文是活动规范文档的权威解释语言。代码标识、文件名、CLI、协议字段、枚举值、任务标签和数学符号保持原文。

以下文件属于**关键活动规范文档**，不得只用英文承载关键约束：manifest `alignment_authority.always_read + active_read` 指向的长期对齐 owner，以及当前 `active_experiment_id` 的 `source_doc`。这些文档必须有足够完整的中文规范正文；英文可作辅助镜像，但中文正文缺失时不得把英文解释当当前 authority。已进入 frozen target `source_identity` 的历史文件不为满足本条而事后改写。
