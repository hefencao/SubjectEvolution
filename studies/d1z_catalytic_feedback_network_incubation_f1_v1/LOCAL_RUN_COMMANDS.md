# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

clean-v7 density2 scale8/1024 已触发 density stop rule；v8 确认 temporal mixing 进入真实 pre-clip update；v9/v10 定位 positional routing fragmentation，v11 已以 `permutation-invariant-interaction-family-sum-v1` 消除该碎片化。上传的 v11 scale8/1024、8-source long-run 中，8/8 source 都保持 actual route=exchangeable、slot mismatch=0 且 direct route 后 modulation/Action 改变，但 aggregate paired Action divergence 仅 2706/160354=1.688%，未高于 clean-v7 的 1.829%，生态方向仍跨 source 混合。因此停止继续补 routing。

F1-v12 显式启用 shared SubjectVM 的 `dual-exponential-role-neutral-basis-v1` eligibility。slow trace 使用既有 decay `d=0.75`，fast trace 使用派生 `d²=0.5625`；所有 local activity 对两基写入相同 signed mark，node/edge carrier 只遗传 bounded signed temporal mix，plasticity 读取 `slow + mix*fast`。该 basis 不保存 response/contest/phase/event identity，不做固定时间窗或历史 selector；`mix=0` 等价于旧 scalar slow trace。64-founder×64 三 source 与 512-founder×8 双 source bounded mechanism 已确认正负 mix 共存、相邻年龄 basis 线性独立、v11 routing/shadow 合同不回归。

规模规则继续固化在 F1 harness：`founders < 500` 显式 CPU；`founders >= 500` 请求 `auto`，有 GPU 时使用 hybrid GPU、无 GPU 时 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v12 scale8 / density2 / 1024-cycle paired long-run：
# 512 founders / 256 objects / 3072 world ticks / 8 independent sources。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v12_dual_timescale_eligibility_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

解释顺序固定：

1. 先过既有 geometry / response-cause / 8-Action 硬门；污染时停止 science interpretation。
2. `initial_temporal_basis_structure_audit.eligibility_temporal_basis_schema` 必须为 `dual-exponential-role-neutral-basis-v1`；slow/fast decay 应为 `0.75/0.5625`，`adjacent_age_basis_linearly_independent=true`，正负 temporal mix 都必须有 standing variation，且 mix 不得越界。
3. v11 routing 合同必须保持：`interaction_direct_route_fraction_of_reception == interaction_exchangeable_coordinate_route_fraction_of_reception`、`interaction_slot_mismatch_fraction_given_structural_route == 0`，full-shadow Action/modulation exact fraction=1；若回归先修 runtime，不解释 long-run。
4. 与 v11 和 frozen clean-v7 同8 seed比较 paired shared-response Action divergence 的 first onset、总 count/fraction、8-cycle blocks、sources-with-divergence；再比较 intact-vs-cut alive、births、original-responder resource gain。不得把单一 source 的改善当资格。
5. temporal observer 继续只作事后分解：审 response/contest/older contribution、coactivity、sign disagreement 与 clipping/L1 saturation；这些 observer component 不得进入 runtime 或成为 response-specific selector。
6. 只有 dual basis 带来更早/更频繁且跨 source 更稳定的 Action mediation，并开始出现一致生态方向，才继续检验其选择保持；不得事后挑 seed、Action 或 block。
7. 若 v12 仍不能比 v11/clean-v7 形成更 source-stable mediation/生态方向，停止调 `decay`、fast decay、mix clip、seed/horizon 或 density；下一步重新审查 eligibility target/readout/selection identifiability，而不是继续参数 rescue。
