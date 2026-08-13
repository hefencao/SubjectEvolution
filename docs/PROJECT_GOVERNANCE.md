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

### 1.1 路线阻塞恢复审查

连续负结果或连续为同一失败模式追加第二个以上 calibration/control 时，必须暂停局部任务树并执行一次路线恢复审查。审查不是“再想一个控制”，而是重新从项目目标与现有能力资产出发：

1. 重新读取当前 `PROJECT_STATUS`、`SCIENTIFIC_ISSUES`、架构所有权边界和与问题直接相关的既有机制；
2. 明确区分“当前实验门失败”与“目标能力/假设失败”，不得因为局部 stage blocked 就默认放弃整条能力路线；
3. 列出仓库里已经存在但当前任务树没有使用的相关能力、旧 owner、实验工具和冻结证据，并实际检查源码而不是只依赖最近几轮记忆；
4. 对失败给出至少三类互相不同的根因模型，例如信号/暴露不足、候选争用或噪声过高、能力所有权缺失、训练经验分布不含目标状态、评价问题不可识别；
5. 在继续设计 calibration、threshold、null、block 或 selector 前，先比较“提高有效训练/暴露频率”“复用已有学习闭环”“新增真正缺失的能力 substrate”“改变实验任务使目标可识别”等路线；
6. 若已有机制能直接检验关键假设，优先做最小复用实验，不得因为当前进度树把它误判为题外；
7. PARKED/ABANDONED 决策必须记录：失败的是哪一层、仍存活的替代解释、已检查的能力资产，以及重新开启该路线需要出现什么新证据。

这个审查用于防止局部实验树绑架项目主路线。它不授权结果导向 rescue：seed、阈值、方向、环境因果关系和候选结构仍必须遵守预注册与独立 holdout 规则。

### 1.2 被验证能力与探针隔离

任何实验都必须先声明**被验证能力 owner**。实验探针、observer、oracle、selector、causal binder、ground-truth resolver 可以任意精确地用于观测、分层、component test 或下游链路验证，但其输出不得回流参与正在被验证能力的主体路径。

例如：若实验只验证 `selected locus → graph write → future policy/world`，experiment-only selector 可以作为上游探针；若实验验证“Subject Graph 能否自主归因”，同一 selector 只能在主体学习完成后做 observer-side 对齐审计，不能决定候选、target、update sign/magnitude 或 write。不得把“探针选对以后下游可工作”升级解释为“主体自己具有 select/归因能力”。

独立 adapter 可以作为长期架构存在，但其职责只能是**通用信息转导、对齐、容量/时序管理与物理成本结算**。当 adapter 所转换的信息正是实验目标时，必须先单独证明 adapter 的普通运行正确；adapter 不得额外编码该实验所要验证的答案、价值、因果 locus、角色语义或 winner。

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

允许在 promotion 分支重新实现，而不是机械 cherry-pick。最终 main 提交序列应按被接受的职责组织，不按探索轮次组织；允许 1～N 个相互独立、可审查的 coherent commits，不强制压成单提交。普通项目进度的当前状态必须与产生该进度的实质修改处于同一 commit；禁止随后用只修改 `PROJECT_STATUS.md` 的提交追补。`[DOC-GOV]` 只表示文档结构、权威或治理本身发生变化，不承担普通科学/工程进度的状态同步。

### 13.4 源码快照与 Git 历史传输

需要区分三类工件：

| 工件 | 主要职责 | `.git` / 原对象 | 正常 branch reflog | 默认用途 |
|---|---|---:|---:|---|
| complete project handoff archive | 当前正式 main、保留分支、工具与内嵌 replay payload | 可以包含 | 当前仓库已有的 reflog可保留 | 下一轮直接继续 |
| Exact Patch Replay v1 | 从精确 baseline 重演线性 exploration/promotion | 不依赖对象库 | **通过正常 Git 操作重新生成** | 线性历史默认恢复 |
| Git bundle / exploration snapshot | merge topology、旧对象历史与长期归档 | 包含 | 不等于来源机器操作 reflog | 归档/非线性历史 |

release source archive 是否排除 `.git` 由发布合同决定；它与 complete project handoff archive 不是同一工件。跨聊天继续工程项目时可以交付含 `.git` 的完整项目包，避免恢复步骤本身成为新的不确定性。 传统 release source archive 仍必须携带 `PROJECT_ARCHIVE_HANDOFF.json`，明确它不是 branch-history transport。

### 13.5 Exact Patch Replay v1：patches + 受检脚本

旧 `promotion handoff v2` 的 `bundle unbundle + update-ref + synthetic reflog` 只能证明 ref/object 被导入，不能证明目标仓库经历了正常 branch/commit/merge 操作。它因此降级为历史兼容，不再作为线性历史默认恢复语义。

线性历史必须使用 `Exact Patch Replay v1`：

1. 从精确 baseline 为 exploration 和 promotion 分别生成逐提交 `git format-patch -k --binary --full-index`；
2. manifest 记录每个原 commit SHA、tree、parent、author/committer identity/date、patch SHA；
3. 接收仓库必须 clean，`main` 必须位于 manifest baseline 或已完成的 exact promotion head；
4. 脚本用 `git switch -c <branch> <baseline>` 创建正常本地分支；
5. 每个 patch 使用 `git am -k --3way`，并恢复原 committer metadata；每一步生成的 commit SHA/tree 必须与 manifest 精确一致；
6. exploration 与 promotion 全部精确验证后，才允许 `git switch main && git merge --ff-only <promotion>`；
7. 验收必须同时检查 `git log <branch>`、`git reflog <branch>` 和 `git reflog main`。branch commit 必须出现正常的 `am:` reflog，不能只检查 ref 指向；main 必须出现正常 fast-forward merge reflog。

如果 replay 中途失败，脚本只 `git am --abort` 并回到 main，**不得删除已经生成的 replay 分支**。后续重试只有在现有分支恰好是目标 commit 序列的精确前缀、tree 全部一致且已有 commit 都存在正常 `am:` reflog 时才可续跑。旧工具若留下“HEAD 正确但没有 commit replay reflog”的同名 branch，脚本必须改名保留为 `*.legacy-ref-only-<sha>`，然后用原名称重新 replay；不同 SHA 的同名 branch 整体失败，禁止覆盖。

分支删除遵守以下不可放宽的条件：

```text
unique commits relative to baseline == 1
AND branch HEAD is an ancestor of main
```

只有同时成立时自动化才**允许**删除；并非要求删除。任何多提交 branch、未进入 main 的 branch、HOLD/ARCHIVE branch，或只被不同 commit SHA 重新实现到 promotion 的 exploration branch都必须保留。Exact Patch Replay 自身默认不执行 branch delete。

promotion manifest 必须列出 promotion commits 与对应 exploration tree mapping。比如某轮 C5 的 design/preregister 在 exploration 中先 HOLD，后来被正式接受时，manifest 必须明确指出 promotion 中对应的 design commit 已进入 main；操作员不应再逐分支判断“这个 design 到底要不要 merge”。

Exact Patch Replay v1 只接受线性历史。含 merge commit 的探索历史仍应由 Git bundle/snapshot 保存原对象和 topology；正式 promotion 应清理或重做成线性接受序列后再 replay。不得把 flatten 后的 patch series描述成原 merge topology。

正常日常升级必须把 Exact Patch Replay 作为**独立增量工件**交付，而不只把它藏在新的完整项目 ZIP 内。每个增量工件必须包含逐提交 promotion/exploration patches、manifest 与自包含 replay script；最终回复必须给出针对操作员现有仓库的 dry-run/apply/verify 命令。完整项目 ZIP 继续保留，但仅作为新环境或灾难恢复基线，不能要求操作员每轮删除现有项目后重新解压。

日常应用入口统一为 `se-workspace patch replay --project . --dry-run` / `se-workspace patch replay --project . --report <path>`。工具必须从 `se-workspace path patch` 自动发现候选并验证 Exact Patch Replay schema、manifest canonical identity、每个 patch checksum、baseline/promotion identity 与当前 clean main。只允许唯一线性兼容 chain；当前 main 已包含 promotion 时标记 `already-applied`。同一 canonical basename 的 `foo.zip`/`foo(1).zip`/`foo(2).zip` 只有 archive SHA 与 manifest identity 完全相同时才可折叠为 duplicate 并采用无后缀 canonical 文件；内容不同属于 authority ambiguity，必须停止。不得按 mtime 或括号数字选择“最新”。

完整项目交付默认把本轮 replay payload 放进项目内部，例如：

```text
handoffs/<scope>_exact_patch_replay_v1/
├── REPLAY_MANIFEST.json
├── replay.py
├── replay.sh
├── README.md
└── patches/
    ├── exploration/*.patch
    └── promotion/*.patch
```

这样下一轮只需一个完整项目包；旧 handoff zip、bundle、snapshot 可以继续作为历史归档，但不再要求操作员在多个恢复工件之间选择。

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
