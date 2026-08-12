# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

clean-v7 density2 scale8/1024 已完成并触发 density stop rule；v8 已确认 single-scalar eligibility 的 temporal mixing 真实进入 pre-clip update；v9 已确认 interaction carrier 只要真正被遗传 feedback path 消费，就足以改变 graph modulation 与 Action potentials。随后 v10 scale8×64、8-source 确认 positional slot fragmentation：raw reception 仍是全事件输入，但 interaction-family structural route 远高于真实 occupied-slot direct hit，且 8/8 source 的 reception 都只有一个 occupied interaction slot。

F1-v11 因此显式启用 shared SubjectVM 的 `permutation-invariant-interaction-family-sum-v1` routing。该模式不改变 reception owner，也不选择事件：raw all-event slots 仍逐事件保留；任一 hereditary interaction feedback port 只按 carrier coordinate（presence / signed-delta）读取当前全部 slots 的和，去除无语义的同批次 slot index。旧配置缺省仍为 positional routing。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v11 scale8 / density2 / 1024-cycle paired long-run：
# 512 founders / 256 objects / 3072 world ticks / 8 independent sources。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v11_permutation_invariant_routing_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

解释顺序固定：

1. 先过既有 geometry / response-cause / 8-Action 硬门；任一污染先停止 science interpretation。
2. `feedback_modulation_specificity_audit.interaction_routing_schema` 必须为 `permutation-invariant-interaction-family-sum-v1`，full-shadow Action/modulation exact fraction 必须为1。
3. mechanism prediction：`interaction_direct_route_fraction_of_reception` 应与 `interaction_exchangeable_coordinate_route_fraction_of_reception` 重合，`interaction_slot_mismatch_fraction_given_structural_route == 0`；若不成立先修 runtime/observer，不解释 long-run。
4. 确认 direct route 后 interaction 仍能改变 graph modulation 与 Action potentials；同时审 structural route、reception exposure、feedback/plasticity mutation supply 和8 Action，不得把单一 coverage 数字当成适应性。
5. 与 frozen clean-v7 density2、同8 seed严格比较 paired shared-response Action divergence 的 first onset、总 count/fraction、8-cycle blocks、sources-with-divergence；再看 intact-vs-cut alive、births、original-responder resource gain。v10 scale8/64只用于旧 positional routing mechanism baseline，不当 long-run selection baseline。
6. 只有 coverage 提升进一步产生更早/更频繁且跨 source 更稳定的 Action mediation，并开始出现一致生态方向，才继续检验该 substrate 的选择保持；不得事后挑 seed、Action 或窗口。
7. 若 actual routing coverage 明显提高但 Action mediation/生态方向仍不稳定，则停止继续补 routing / 提高 path 概率，返回 v8 已确认的 generic temporal credit representation 问题，设计 role-neutral temporal basis；禁止 response 专属 credit slot、固定时间窗、historical selector、A7/value/reward/threshold 或缩 Action 空间。

本轮不再追加 64-cycle observer gate：permutation-invariant route 的逐端口语义已由 shared-runtime 单元测试、3-source scale1×64 与 2-source scale8×8 mechanism smoke 验证；真正需要的新证据是多代 long-run 是否把新增可辨识 routing 转化为可选择行为差异。
