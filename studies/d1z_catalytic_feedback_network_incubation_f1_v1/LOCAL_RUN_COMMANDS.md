# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

clean-v7 density2 scale8/1024 已完成并触发 stop rule：不再继续4×/8× density或机械延长tick。F1-v8 scale8/64确认single-scalar eligibility的temporal mixing真实进入pre-clip update；F1-v9 scale8/64又确认当前interaction carrier只要真的命中遗传feedback path，就足以稳定改变graph modulation和Action potentials，故readout不是近端瓶颈。

F1-v10仍不修改学习规则。它只把v9 observer扩展为route exchangeability decomposition：对真实interaction reception行分别统计已有interaction-family structural path、真实命中当前occupied positional slot的direct route，以及“只忽略slot编号但保持presence/signed-delta coordinate不变”时的observer-only counterfactual coverage。该counterfactual绝不进入runtime/policy/plasticity，不是新的通配路由实现。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v10 scale8 bounded route-exchangeability confirmation：
# 512 founders / 256 objects / density2；64 cycles只用于routing mechanism audit，
# 不是多代选择“长程”，不得据此判断RL/lifecycle成功与否。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v10_route_exchangeability_scale8_64cycle_development.json" \
  --cycles 64 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

读取v10 bounded结果仍先过既有硬门，再解释slot exchangeability：

1. `staging_geometry_audit.contact_clear == true`；response/access accidental contested loss全0；`different_nonzero_conditioning_event == 0`；8 Action完整。
2. `feedback_modulation_specificity_audit.full_shadow_action_exact_fraction == 1.0` 且 `full_shadow_modulation_exact_fraction == 1.0`。任一source不满足就先修observer/replay身份。
3. 先确认v9结论：`interaction_direct_route_fraction_of_reception`仍低，但direct行的 `interaction_changed_graph_modulation_fraction_of_direct == 1.0`、`interaction_changed_action_potential_fraction_of_direct == 1.0`，并审 `interaction_graph_modulation_marginal_abs_to_full_abs_ratio`。
4. 再比较 `interaction_structural_route_fraction_of_reception`、`interaction_exchangeable_coordinate_route_fraction_of_reception` 与真实 `interaction_direct_route_fraction_of_reception`。必须满足 `direct <= exchangeable <= structural`。
5. 看 `interaction_single_occupied_slot_fraction_of_reception` 与 `interaction_mean_occupied_slots_per_reception_row`。若绝大多数行只有一个occupied slot，同时 `structural/exchangeable >> direct`、`interaction_slot_mismatch_fraction_given_structural_route`较高，则说明按reception位置编号的all-event slots正在碎片化已存在的interaction-family遗传routing。
6. 只有上述scale8证据成立，下一轮才允许设计generic、role-neutral、permutation-invariant interaction carrier routing/aggregation substrate；它必须保留所有事件无选择接入、不得选latest/best/causal event，也不得携带event identity/value。随后必须重新跑shared-runtime SCOPED/FULL与新的scale8多代paired long-run。
7. 若scale8中exchangeable与direct差距很小，则不加substrate，回到selection/training distribution + 已确认的temporal credit mixing。

禁止恢复 A7/Stage-3B/C/K3 selector/value、缩 Action 空间、调 seed/threshold 救结果，也禁止把v8/v9/v10 observer字段变成SubjectVM可见的response专属credit channel或phase/event标签。
