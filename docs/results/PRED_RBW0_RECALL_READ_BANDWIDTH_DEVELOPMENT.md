# PRED-RBW0 ThoughtEvent 多坐标召回读取带宽 — development

## 结论

PRED-RBW0 在冻结 target `67f329ebb53c...`、fresh `70601..70604` 上为 **DEVELOPMENT_SUPPORTED 4/4**；独立 raw-only assessor 同样为 4/4 all-gates。

这只资格化一个很窄的 shared-runtime route：在已经由现有 fact-addressed selector 选中同一条 strict-prior ThoughtEvent 后，一个完整 graph-produced token 可以通过 bounded 多个 `node_recall_port/node_recall_gate` 在**同一次 live Subject Graph activation**中同时暴露多个独立坐标。它不要求第二 memory owner、第二 graph pass、multi-history merge，也不定义 goal/desire 的固定语义坐标。

## 冻结设计

- 16 subjects / seed；token width 8；读取坐标固定为 0..3。
- 每个 subject 都有一个较老 current-fact-matching ThoughtEvent 和一个较新 distractor；三臂共享完全相同的 arena、current fact 和 selected event identity。
- `multi`：4 个 token coordinates → 4 个独立 recall nodes → 一个 phase-1 integrator。
- `single`：同一 selected token 只保留 coordinate 0 读取。
- `cut`：4 条 recall path 结构保持，但 gate 全为 0；selector 仍运行。
- integrator audit-only 固定权重 `[1,2,4,8]`，只用于证明四个独立坐标在 downstream 同时可用，不代表 value/goal 语义。

## Fresh development

四个 fresh seeds `70601..70604` 全部满足全部 gates：

- 64/64 formal rows 在 multi/single/cut 三臂选择同一个预期 strict-prior ThoughtEvent；
- multi 每 seed active ingress=64（16 rows × 4 coordinates）；aggregate=256；
- single 每 seed active ingress=16；aggregate=64；
- cut active ingress=0，但每 seed 仍有 64 次 configured recall-node execution；aggregate=256；
- multi 精确恢复四个独立 token coordinates；single 只有 coordinate 0 非零；cut recall state 全零；
- multi downstream integrator 精确等于四坐标按 `[1,2,4,8]` 的冻结组合；single/cut 对照精确；
- 三臂每个 seed 都只执行 1 次 live activation；
- independent raw-only assessor 不导入 experiment module，并独立重算全部 gates，4/4 all-gates。

## 解释

这关闭的是 bounded route explanation：**PRED-CTX0 已经能正确选中相关 ThoughtEvent，但 legacy single-ingress 合同使一个可能包含多个 latent thought dimensions 的完整 token 无法在同一 activation 中同时被读取。** 新 opt-in schema 证明读取带宽可以扩大，而不改变旧 single-path schema。

它不证明：

- goal/desire 一定存在于某个固定 token coordinate；
- predictor / solver 已经会产生 branch-conditioned token query；
- prediction-failure evidence 已可递归 recall；
- cognitive microsteps / planner / rollout；
- long-horizon prediction；
- general value / Q / reward；
- `TOPO-T0`。

下一步必须重新 state-first 审查已有 `bounded-delayed-token-similarity-candidate-v1` 是否可复用为 **Shared ThoughtEvent Recall 的 branch-neutral token query schema**；只有 route 缺口明确后才准入，不能因为 RBW0 阳性就直接实现 deep solver。
