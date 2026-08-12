# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

clean-v7 density2 scale8/1024 已完成并触发 stop rule：不再继续4×/8× density或机械延长tick。随后F1-v8 scale8/64、8-source mechanism panel确认single-scalar accumulating eligibility的temporal mixing真实进入pre-clip plasticity proposal，而且跨source组成高度不同；这不是“contest固定占优”，也不是clip/L1 saturation。F1-v9不改变学习规则，只增加observer-only exact shadow来分离第二个疑点：当前A6/A9 interaction carrier是否真的能经现有feedback routing改变endogenous graph modulation与Action potentials。

v9 full shadow必须以同一pre-access SubjectVM state、同一objective input、previous Action/Objective-Fact和当前interaction carrier bit-exact复现authoritative Action/modulation；paired cut shadow随后只把本ticklow-semantic interaction carrier置零。shadow不进入policy、Subject Graph、plasticity、inheritance、world settlement或random stream，因此不是新的credit slot、temporal selector或value authority。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v9 scale8 bounded mechanism confirmation：
# 512 founders / 256 objects / density2；64 cycles只用于routing/modulation mechanism audit，
# 不是多代选择“长程”，不得据此判断RL/lifecycle成功与否。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v9_modulation_specificity_scale8_64cycle_development.json" \
  --cycles 64 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

读取v9 bounded结果仍先过既有机制硬门，再回答modulation specificity，不重复用64-cycle替代长程选择证据：

1. `staging_geometry_audit.contact_clear == true`；response/access accidental contested loss与access OI1 rejection全0；`different_nonzero_conditioning_event == 0`；8 Action完整。
2. `feedback_modulation_specificity_audit.full_shadow_action_exact_fraction == 1.0` 且 `full_shadow_modulation_exact_fraction == 1.0`。任一source不满足就先修observer/replay身份，不解释paired shadow。
3. 看 `interaction_direct_route_fraction_of_reception`：它回答当前low-semantic interaction carrier在真实接收时有多少行被现有遗传feedback path直接消费，不是人为的coverage门。
4. 只在direct-route行上看 `interaction_changed_graph_modulation_fraction_of_direct`、`interaction_changed_action_potential_fraction_of_direct`、`interaction_only_route_fraction_of_direct`、`base_feedback_route_rows`。
5. 比较 `interaction_graph_modulation_marginal_abs_to_full_abs_ratio` 与 `cut_graph_modulation_abs_to_full_abs_ratio`。若direct route存在时interaction marginal足够强，但coverage长期稀疏，则问题更靠近routing/training distribution + temporal credit representation；不能据此把interaction route概率人工调高。
6. 若direct route普遍存在却interaction marginal接近0，则再审当前graph-mean modulation readout是否需要更通用、可遗传的role-neutral readout；仍禁止固定feedback head、reward、A7/K3 selector。
7. v9 observer不改变动力学，因此不需要再跑一份1024-cycle重复clean-v7；只有后续真正修改shared learning substrate时才进入新的scale8多代paired long-run。

禁止恢复 A7/Stage-3B/C/K3 selector/value、缩 Action 空间、调 seed/threshold 救结果，也禁止把v8/v9 observer字段变成SubjectVM可见的response专属credit channel或phase标签。
