# Git accepted-lineage checkpoint — 2026-09-02

## 1. 原因

`main` 长期停留在 `72a7fa21`，而 accepted SubjectEvolution integration lineage 已推进到 `264d42ed`。旧 `evolve-subject/selection-policy-phase-trace-v1` 名称也早已与实际研究主题失配。继续积累会同时放大 promotion、验证、provenance 与 branch-name 债务。

## 2. 拓扑审计

- old main：`72a7fa21`
- checkpoint tip：`264d42ed`
- `main..tip`：334 commits
- `tip..main`：0
- merge commits：0
- `[BRANCH-EXP]` / `[PARAM-EXP]`：0
- prefix composition：262 `[EVOLVE-SUBJECT]`、42 `[ENGINEERING]`、28 `[DOC-GOV]`、1 `[EVOLVE-ENV]`、1 legacy untyped commit (`556955ab`)
- 处置：保留所有原 SHA，以 `ff-only` 推进 local `main`；不 squash、不 rebase、不 mass-cherry-pick。

这证明该区间是长期未 checkpoint 的 accepted integration lineage，而不是应当 HOLD 的 exploration history。

## 3. 已知 legacy commit-cohesion 债务

当前 cohesion checker 对旧 `main..tip` 精确识别出 11 个历史违规。它们不被删除或伪装为合规；本 checkpoint 只承认这些债务已经被后续当前状态吸收，未来 checker 继续严格阻断同类新提交：

- `7c98ba7f` — status-only chain map
- `85e03fe9` — manifest backfill without same-commit PROJECT_STATUS
- `1a3b344d` — ledger backfill without same-commit PROJECT_STATUS
- `a932b79b` — R4 engineering progress without same-commit PROJECT_STATUS
- `e47a6e60` — deep-chain mechanism progress without same-commit PROJECT_STATUS
- `76aaf394` — R5 panel design progress without same-commit PROJECT_STATUS
- `f91667ed` — R5 ledger backfill without same-commit PROJECT_STATUS
- `3a381c5f` — R5 partial runner progress without same-commit PROJECT_STATUS
- `c195f015` — exposure qualification execution without same-commit PROJECT_STATUS
- `6b536796` — status-only exposure qualification update
- `4d5222d6` — `.codegraph/` engineering commit without same-commit PROJECT_STATUS

这些 commit 不重写，因为重写会破坏后续 source commit、target、result 与 evidence provenance。

## 4. checkpoint 验证

在 tip `264d42ed` 上重新建立 current-tree aggregate FULL：

- core files：283
- shards：5
- batches：62/62
- failures：0
- timeouts：0
- source fingerprint：`6ba3fccddddf4456f515dc47f43caaf8b22eda9b8a948f8e8edef4f69d7b6977`
- machine governance：15/15
- Git：`main` 为严格祖先、range 无 merge、`git fsck --full --no-dangling` clean

首轮 aggregate FULL 在旧 core test 读取 fingerprint 外 `studies/*/README.md` 时失败；`264d42ed` 将 runbook scan 收紧到 core fingerprint 边界后，新的 fingerprint 从 0/62 重跑并完整通过。

## 5. 防复发

从本 checkpoint 起，accepted work branch 的 `main..HEAD` hard budget 固定为 12 commits，且 `main` 必须保持 HEAD 的祖先。完整 work unit 应更早 checkpoint。exploration/parameter branches 不受该预算推动进入 main。
