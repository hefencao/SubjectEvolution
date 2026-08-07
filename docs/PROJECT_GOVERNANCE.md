# SubjectEvolution 项目治理规则

职责：规定跨版本长期有效的任务选择、执行、冻结、记录和交接规则。具体命令深度由 `docs/WORKFLOW_PROFILES.md` 管理；仓库级代理规则由 `AGENTS.md` 汇总。

## 1. 每轮治理检查

每次迭代都必须进行一次轻量治理检查：

1. **预期检查**：观察结果是否偏离预注册预期？
2. **根因检查**：偏离来自操纵、支持、身份/导出、观测覆盖、source 健康，还是实际科学效应？
3. **任务检查**：当前任务应继续、停在前置条件，还是重新分类？
4. **原则检查**：本轮是否发现新的长期规则，或修改了现有规则？
5. **文档检查**：是否仍有长期规则只存在于聊天或单轮迭代记录中？

意外结果不自动意味着要改机制。前置资格失败也不等于下游假设失败。

## 2. 类型化工作、分支纪律与 main 晋升

每项修改必须有且只有一个主要类型和 Git 标题：

```text
[TYPE] scope: imperative summary
```

主线科学实验、替代分支实验、参数探索、环境演化代码、主体能力演化代码、工程修改、文档治理和发布组装是不同工作类别。改变环境或可演化主体能力的代码，不能隐藏在普通实验标签中。

竞争实验和参数探索必须使用独立分支。其默认集成处置为 `HOLD`，不是“完成后合并”。探索分支可以包含多个递进提交、失败尝试和临时诊断，但这些提交默认只属于探索历史。

main 只接收经过明确晋升审查的内容。允许晋升的基础包括：

- 可复用机制、审计工具或共享工程能力；
- 改变权威科学状态、关闭或打开活动问题的重要证据；
- 被正式选定的默认参数、配置或协议；
- 真实 bug、兼容、数据完整性、架构或治理修复。

没有状态变化的参数失败、重复零结果、未选中的候选、一次性运行胶水和仅用于定位的临时输出不得整体进入 main。即使它们有正式结果包，也可以只保留在项目外 evidence 和 exploration snapshot 中。

晋升时必须从 main 新建 `promote/<scope>`，挑拣或干净重做必要提交。不得整体 merge 探索分支；不得以“保持分支历史”为理由把无关参数点和失败尝试带入 main。

## 3. 遗传或社会推断前的环境成熟度

环境构建先于筛选和社会解释。一个 source 要支持这些结论，必须通过预先声明的相关门：

- 可行种群与周转；
- 足够代际深度与创始者替换；
- 物理异质性与机会结构；
- 相关材料或信息依赖；
- 覆盖最长已配置外部强迫周期的观测范围。

单个 source 可用于调试共享环境参数，但不能授权冻结的遗传、生态、社会或主体性结论。

深度瓶颈后的种群反弹不能单独恢复 source 资格；还必须检查谱系广度和替换程度。

## 4. 能力开发优先检查集成系统

当健康底物中已存在多个机制和环境轴时，应先研究集成系统，不得自动为每个基因分别创建环境、候选台账或成对实验。

应先用有限的多代 panel 识别：哪些能力不存在、未使用、成本错误、环境不支持，或在成熟前丢失。只有获得这些证据后，才修改共享接口、发育时程、成本预算或物理机会。

健康门只用于确认载体底物合格，不用于选择偏好能力，也不证明适应。

## 5. 操纵、暴露与观测

因果操纵必须证明实际发生。必要检查可包括：

- 预定 target 和 route 确实改变；
- control 预留了匹配预算但没有改变状态；
- branch 随机流和 source 身份保持对齐；
- 实际 dose 与 duration 符合声明；
- rollback 或 finalization 按要求完成；
- 观测窗口覆盖了可能的下游效应。

暴露研究必须区分：

1. live-ledger dose；
2. 共同 evaluation support；
3. observation coverage。

如果改变 exposure 会改变导出前完成的窗口集合，则 rollback-complete window 不能在没有共同支持修正时作为主要传播估计器。

## 6. 重复与推断身份

普通主要重复单位是独立 source checkpoint，或其他预注册的独立世界历史。同一 source 内的事件、实体、窗口、坐标和 tick 是相关证据。

冻结推断必须明确绑定：

- 归一化配置；
- source checkpoint 与权威状态 hash；
- branch role 与 paired family；
- random-stream policy；
- manipulation policy；
- export schema 与 finalization 状态；
- assessment 版本与输入 checksum。

研究可以在前置门停止。此时下游预测状态是“未测试”，而不是“获得支持”或“被反驳”。

## 7. 候选集合与 portfolio 边界

探索分析可以发现候选机制、参数区域、source family 或测量方法，但不得在同一数据上选择候选后又宣称独立确认。

存在多个候选时必须：

- 记录完整候选集合和选择规则；
- 分开 calibration source 与 inference source；
- 在独立 panel 前冻结所选候选；
- 在证据包中保留失败和零结果 source；
- 不得把单个成功坐标、seed 或 branch 提升为通用机制结论。

## 8. Subject Graph VM 治理

### 8.1 架构先验与具体认知必须分开

项目可以固定有限区域、路由阶段、通用算子、状态容量、eligibility、provenance 和成本；不得把语义化收益台账、固定 reward、trust、hostility、group identity、knowledge value 或角色专属 policy 作为答案编码进去。

### 8.2 单一路由所有权

当 Subject Graph VM 拥有可选的主路径 action-residual 时，legacy knowledge residual、latent router、quantized working-memory 和 sparse-selection route 不得作为竞争所有者同时执行。旧实现可以保留用于旧 checkpoint、消融和固定认知基线，但不能自动迁入 Subject VM 身份。

### 8.3 Bootstrap 机制

固定 bootstrap attention、readout 和 addressing 只是工程塑形工具。其 score、rank、margin、selected identity 或 update route 没有内在价值含义。历史分析分箱不得混同为 runtime comparator 语义。

### 8.4 临时写入边界

临时写入必须具有有限 target family、明确 delta 上限、control reservation、transaction identity、later-tick visibility、rollback 和 export-boundary finalization。

没有独立协议和更强重复证据，不得启用自动 keep/revert、learned weight、adaptive exposure 或永久 retention。

## 9. 冻结结果与工作区边界

生成的分析、checkpoint、结果包、补丁目录和操作员工作区配置默认保留在项目树外；只有紧凑且明确获准的冻结产物可以进入跟踪树。

冻结结果必须：

- 用 checksum 和 lineage 绑定输入；
- 包含足以复现完整运行链的元数据；
- 包含零结果、失败和提前停止的 branch；
- 逐组件汇总证据，不得隐藏标量化；
- 区分暂定解释与获授权结论。

`se-workspace` 管理本地 result 和 patch 目录。study runner 只读取这些设置，不拥有它们。

## 10. 声明式研究执行

正式研究使用版本化的声明式 workflow。参数必须有类型、默认值和说明。执行前必须能够检查渲染后的精确 argv，调用时不得无声经过 shell。

workflow 必须记录前置门、source panel、branch plan、assessment、打包步骤和预期输出。看到结果后修改 workflow，必须建立新的类型化协议。

## 11. 文档权威

活动文档职责不得重叠：

| 内容 | 权威位置 |
|---|---|
| 项目使命与解释限制 | `PROJECT_CHARTER.md` |
| 长期流程与推断规则 | `PROJECT_GOVERNANCE.md` 与 `AGENTS.md` |
| 当前结构架构 | `ARCHITECTURE.md` |
| 当前 Subject Graph VM 机制合同 | `PARTITIONED_SUBJECT_GRAPH_VM.md` |
| 尚未实现的 ThoughtEvent、思维链与语言研究合同 | `THOUGHT_EVENT_LANGUAGE_COGNITION.md` |
| 当前类型化任务树 | `PROJECT_STATUS.md` |
| 当前未解决科学问题 | `SCIENTIFIC_ISSUES.md` |
| 已冻结且验证的科学结果 | `docs/results/` |
| 当前迭代计划和工作记录 | `docs/迭代/` |
| 可执行实验身份 | `protocols/decisions/` 与 `studies/*/workflow.toml` |
| 已交付版本历史 | `CHANGELOG.md` |

暂定或预期结果只能留在分析输出或当前迭代记录中。Architecture、Charter、Governance、Status 和 Scientific Issues 都不是版本日志。

结果冻结后，只在相应 result ledger 中总结一次完整运行链，不得把同一叙事复制到多个活动文档。

## 12. 工作流深度与交接

验证等级与交付类型由 `docs/WORKFLOW_PROFILES.md` 选择：

- `DOCS/PARAMETER/SCOPED/INTEGRATION/FULL/RELEASE` 描述验证深度；
- `SCOPED-FIX/STANDARD-CODE/SCIENTIFIC-FREEZE` 描述工作性质；
- `EXPLORATION-HANDOFF` 用于 `HOLD/ARCHIVE` 分支继续、外部运行或证据保存；
- `RELEASE-HANDOFF` 只用于 `PROMOTE` 后的 main 版本归档、补丁重放和可迁移性证据。

正式科学冻结不自动要求 `FULL`，探索 snapshot 不自动要求版本升级。例行通过项写入证据文件；聊天只报告仍然存在的真实非 GPU 错误、科学结论和用户要求的交接命令。

## 13. 探索保留、外部记录与延迟晋升

### 13.1 三种集成处置

| 处置 | 含义 | main 行为 |
|---|---|---|
| `HOLD` | 结果尚未达到晋升门，后续可能继续或与其他探索组合 | 不合并、不升版本、不写 CHANGELOG |
| `PROMOTE` | 已满足至少一项晋升基础 | 从 main 建 promotion 分支，挑拣或重做 |
| `ARCHIVE` | 当前方向终止，但需保存证据和可追溯代码 | 不合并；保留项目外 record、patch、snapshot |

科学冻结与 main 晋升不是同一动作。一个负结果可以被完整冻结，但若它没有改变活动决策、没有新增复用工具，也可以保持 `HOLD/ARCHIVE`。反之，一个小型审计工具即使没有科学结论，也可能因复用价值而晋升。

### 13.2 项目外探索记录

`se-workspace exploration-record` 在外部 result 目录下保存：

- baseline ref/commit；
- branch/head 和 `baseline..HEAD` 全部提交；
- evidence path 与 SHA-256；
- `HOLD/PROMOTE/ARCHIVE`；
- 科学或工程结果类型；
- 推荐晋升提交；
- 晋升时需要的验证等级。

该记录不进入 main，也不要求当前分支先改版本。`scripts/package_exploration_snapshot.py` 可生成带 `EXPLORATION_HANDOFF.json` 的 branch snapshot，供后续聊天或本地运行继续使用；snapshot 不是 release，保留基线 main 版本。

### 13.3 延迟挑拣

当多个探索分支共同形成一个可晋升结论时，应回到 main 后建立一个 promotion 分支，按依赖顺序执行：

```bash
git switch main
git switch -c promote/<scope>
git cherry-pick -n <selected-commit-1> <selected-commit-2>
# 删除临时胶水、统一接口、补正式文档与测试
git commit -m "[TYPE] scope: promote accepted mechanism or evidence"
```

允许在 promotion 分支重新实现，而不是机械 cherry-pick。最终 main 提交序列应按被接受的职责组织，不按探索轮次组织；允许 1～N 个相互独立、可审查的 coherent commits，不强制压成单提交。

### 13.4 源码快照与 Git 历史传输

release project archive 与 exploration snapshot 不是同一种工件：

| 工件 | 主要职责 | 原 Git 对象 | 原 commit SHA | 分支继续 |
|---|---|---:|---:|---:|
| release project archive | main 源码、构建、测试、补丁应用基线 | 不含 | 不保留 | 不支持 |
| cumulative binary patch | 从等价 baseline 恢复最终树 | 不含 | 不保留 | 不支持提交边界 |
| format-patch series | 在线性历史上重建逐提交 diff 与消息 | 不含对象库 | 重建后变化 | 有限支持 |
| self-contained Git bundle | 恢复原 branch、commit graph 与对象 | 包含 | 保留 | 完整支持 |
| promotion handoff | 绑定 promotion tree 与原探索/正式提交历史 | 内嵌两个历史载荷 | 两侧均保留 | 完整支持 |

因此 release archive 中没有 `.git` 是正常且必要的：不得把本地 remote、reflog、对象垃圾、凭据配置和操作员历史打进发布包。但该 archive 必须写入 `PROJECT_ARCHIVE_HANDOFF.json`，明确声明它不是 branch-history transport。

### 13.5 Promotion patch、精确 refs 与完整历史绑定

`git diff`/patch 天生只保存 tree delta，不能保存 branch ref、commit graph、原 commit SHA、作者、签名和 merge topology。凡 promotion 来源于探索分支，patch 不得单独作为完整交付；必须生成 promotion handoff v2。

默认恢复语义是**向当前仓库原地导入 refs**，而不是克隆两个新仓库。跨版本场景先解压 Handoff 并使用内嵌恢复脚本：

```bash
python <extracted-handoff>/*/commands/restore_refs.py --project . --dry-run
python <extracted-handoff>/*/commands/restore_refs.py --project .
```

当当前仓库已经包含同版或更新兼容的 Handoff 实现时，也可使用仓库 CLI：

```bash
se-promotion-handoff verify --handoff <promotion-handoff.zip>
se-promotion-handoff restore --handoff <promotion-handoff.zip> --project .
```

恢复后必须同时存在：

- `refs/heads/<promotion-branch>` → 原 promotion commit；
- `refs/heads/<exploration-branch>` → 原 exploration HEAD；
- `refs/se/handoffs/<handoff-id>/{baseline,promotion,exploration}` → 稳定审计 refs。

该操作只运行 `git bundle unbundle` 与 `git update-ref`：新 ref 使用 `--create-reflog -m "SubjectEvolution handoff restore <handoff-id>"` 写入 synthetic restore reflog，同时不得 checkout、移动 `HEAD`、改变当前分支、index 或工作树。同名 ref 已指向同一 SHA 且已有有效 reflog 时保持幂等；旧版 restore 留下的空/缺失 reflog 会在确认 ref SHA 精确且不是当前 checkout 分支后 delete→recreate 同一 SHA 来补写审计 entry，若中途中断再次 restore 即可恢复。指向不同 SHA 时仍整体失败，禁止静默覆盖。

Handoff 不伪造来源机器的原始 operator/`HEAD` reflog、checkout 时间线或本地操作顺序；这些不是 commit graph 的权威组成。精确 commit/parent 历史由 bundle 与 branch refs 恢复，恢复动作本身则由 branch/audit refs 上的 synthetic reflog 记录。检查时应使用 `git reflog show <branch>` 或 `git reflog --all`；普通 `git reflog` 默认只显示当前 `HEAD`，而 `HEAD` 在原地 restore 中按合同保持不变。

**跨版本恢复时必须优先使用 Handoff 内嵌的 `commands/restore_refs.py`。** 旧 baseline 中的 `se.cmd.promotion_handoff` 可能早于当前 Handoff 的 reflog、冲突或恢复合同，不能要求旧代码理解未来 Handoff 语义。仓库 CLI 只有在目标仓库已经包含该 Handoff 实现或更新兼容实现时才视为等价入口；内嵌脚本是随 Handoff checksum 绑定的跨版本权威恢复程序。

只有明确需要两个隔离审查目录时，才允许：

```bash
se-promotion-handoff clone-histories \
  --handoff <promotion-handoff.zip> \
  --promotion-clone-to <promotion-repo> \
  --exploration-clone-to <exploration-repo>
```

`clone-histories` 不是默认 restore，也不能用两个新目录代替当前仓库的分支记录。

```text
promotion-handoff-v2.zip
├── PROMOTION_HANDOFF.json
├── artifacts/
│   ├── promotion.patch
│   ├── promotion.bundle
│   ├── exploration.bundle
│   └── exploration_snapshot.zip
├── patches/
│   ├── promotion/*.patch       # 仅线性历史
│   └── exploration/*.patch     # 仅线性历史
├── commands/
│   ├── restore_refs.py
│   ├── restore_refs.sh
│   ├── restore_refs.ps1
│   ├── IMPORT_PLAN.json
│   └── GIT_COMMANDS.md
├── PATCH_REPLAY_LIMITATIONS.md
└── VERIFY.md
```

其中 bundle 是精确历史的权威载荷；format-patch 和 binary patch 只是审计/回退载荷。patch 重放存在以下限制：

- 重建 commit SHA 会变化；
- merge topology 由 bundle 保留；GPG 签名按原 commit object 保留，但来源机器的 operator/`HEAD` reflog 与不可达对象不会作为本地操作历史重建；restore 只新增带 Handoff ID 的 synthetic ref reflog；
- baseline 漂移、CRLF、文件 mode、submodule/LFS 和 binary conflict 可能导致失败或不同 tree；
- patch 应用会修改工作树，而 bundle ref import 不会；
- shell/PowerShell 命令存在平台和引用差异，必须由 checksum 绑定的脚本执行，不能手工省略冲突检查。

旧 v1 handoff 可升级：

```bash
se-promotion-handoff upgrade \
  --handoff <old-v1-handoff.zip> \
  --output <new-v2-handoff.zip>
```

每轮最终说明必须至少给出 `verify` 与原地 `restore --project .` 命令；若用户明确要求隔离审查，再附 `clone-histories`。只有完整 handoff 可称为 promotion history handoff；单独 patch 只能称为 tree migration artifact。

portable exploration snapshot 必须包含：

- `EXPLORATION_HANDOFF.json`；
- `EXPLORATION_HISTORY/history.bundle`；
- `EXPLORATION_HISTORY/cumulative.patch`；
- `EXPLORATION_HISTORY/commit_graph.json`；
- 线性历史的 `EXPLORATION_HISTORY/format-patch/`；
- 每项载荷的 SHA-256 与 restore instruction。

snapshot 必须从干净、具名分支生成，并验证 baseline commit 是 HEAD 祖先。原样继续时从 bundle clone；在权威 main checkout 晋升时 fetch bundle 后挑拣选定非 merge commits。即使 main checkout 是由 release archive 初始化的 synthetic baseline，也可以 fetch bundle 后 cherry-pick，因为 bundle 提供原 commit 与 parent objects；但 synthetic main 自身的历史 SHA 仍不等于原 main。若没有 bundle，release archive 只能配合 cumulative patch 恢复最终树，或在线性历史上用 format-patch 重建提交，不能声称恢复了原 SHA。

示例：

```bash
unzip <snapshot.zip> '*/EXPLORATION_HISTORY/history.bundle' -d <temporary-dir>
git fetch <temporary-dir>/*/EXPLORATION_HISTORY/history.bundle \
  refs/heads/<exploration-branch>:refs/remotes/exploration/<name>
git switch main
git switch -c promote/<scope>
git cherry-pick -n <selected-commit-1> <selected-commit-2>
# 按职责清理并形成一个或少量正式提交
```

exploration record 只负责索引 branch/head、commit graph、证据和处置；它本身不是历史载荷。删除原分支前，`HOLD/ARCHIVE` 必须至少保存一个含 bundle 的 portable snapshot。
