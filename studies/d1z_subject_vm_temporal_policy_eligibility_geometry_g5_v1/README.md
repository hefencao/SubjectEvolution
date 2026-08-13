# SG-11G5：temporal policy-eligibility geometry causal-boundary audit

G4 的 reversal negative 保持冻结。本 study 不修改 G4 结果，而是独立重跑高置信 forward 状态后，纠正其 observer-only eligibility 分解的因果边界。

关键点：`SubjectVMRuntime.activate()` 会先推进/衰减旧 eligibility，然后 ordinary categorical Action 才采样并提交 sampled-policy eligibility。因此 `terminal mark` 必须定义为：

```text
post-terminal-commit eligibility
- post-activation / pre-terminal-commit eligibility
```

不能使用 pre-activation eligibility 做差。

本 study 同时启用仓库既有 `dual-exponential-role-neutral-basis-v1`，但把所有 `node/edge_eligibility_temporal_mix` 固定为 `0`。fast trace 因而只供 observer 分解，不参与主体学习。observer 额外报告固定 `+1` unit combination 作为几何诊断；该组合不写回主体，也不是候选正式机制。

禁止：terminal/latest selector、response-window owner、outcome identity credit、A7/causal resolver、decay/horizon/learning-rate rescue。

Formal panel reuses the frozen G4 formal seeds and the G4 intact RNG namespace. This is intentional: G5 is a trajectory-matched correction/audit of the observer decomposition, not a new independent capability replication. The dual fast trace remains subject-neutral (`temporal_mix=0`).

## Formal result

Formal G4-panel replay: forward source health `7/8`; corrected cumulative-history-dominance source `4/8`; existing dual-basis recency-separation source `7/8`.

Status: `G4-HISTORY-DOMINANCE-LOCALIZATION-NOT-QUALIFIED-AFTER-CAUSAL-BOUNDARY-CORRECTION`.

The pre-correction legacy ratio is reproduced exactly against frozen G4, while forward metrics are also exact (`max abs diff = 0`). Therefore the G4 reversal negative remains valid, but cumulative hidden-history dominance is not qualified as the single root cause. The paired observer-only root-cause comparison is descriptive only and prioritizes separating reversed-Action exposure / policy confidence from thought-period ordinary Action accumulation before changing shared runtime.
