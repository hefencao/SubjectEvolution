# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

clean-v7 density2 scale8/1024 已完成并通过 geometry/cause 硬门。与 clean-v5 density1 相同8 seed相比，2×将 shared response slots 从89754提高到167917，但 aggregate paired Action divergence只从1.403%提高到1.829%，仅5/8 source的fraction提高，且 lifecycle 方向仍混合。因此按既定stop rule，**停止继续4×/8× density与机械延长tick**。F1-v8不是新的学习规则，而是 observer-only credit-identifiability audit：在真实 access delayed interaction reception 且feedback routed的行上，把真实pre-clip plasticity proposal分解为response / immediately-following contest / older residual，量化当前single-scalar accumulating eligibility的实际credit混合；它不改变SubjectVM状态，也不给主体phase/event identity。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v8 scale8 bounded mechanism panel：
# 512 founders / 256 objects / density2；64 cycles只用于credit mechanism audit，
# 不是多代选择“长程”，不得据此判断RL/lifecycle成功与否。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v8_credit_identifiability_scale8_64cycle_development.json" \
  --cycles 64 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

读取v8 bounded结果只回答机制问题，不重复用64-cycle替代长程选择证据：

1. 仍先要求 `staging_geometry_audit.contact_clear == true`，response/access accidental contested loss与access OI1 rejection全0；`response_cause_persistence_audit.different_nonzero_conditioning_event == 0`。
2. `temporal_eligibility_mixing_audit.access_interaction_reception_rows` 必须非零；检查其中有多少行实际 `feedback_routed` / nonzero modulation。
3. 比较 `raw_response/contest/older_share_of_all_component_update_abs`；Action-output局部看对应 `raw_output_*`。这些是observer decomposition，不是subject-side temporal labels。
4. 看 `response_contest_coactive_fraction`、`response_contest_opposite_sign_fraction_given_coactive`、`response_actual_sign_disagreement_fraction`。若coactivity高且不同source贡献结构明显变化，说明single scalar trace缺乏可稳定分离的时间表示；不得用固定phase selector“修正”。
5. 检查 `per_target_clip_candidate_targets` 与 `global_l1_envelope_candidate_rows`，先排除真正的clip/saturation才讨论credit representation。
6. 同时审查 `feedback_modulation_audit`：如果response/contest/access modulation仍几乎只表现为source-level常量而非feedback-conditioned differential，则credit trace和modulation都可能是瓶颈，不能只改eligibility。
7. v8 observer不改变动力学，因此不需要再跑一份1024-cycle来重复v7的生态结果；只有后续真正修改shared learning substrate时，才重新做足够多代的scale8长程paired panel。

禁止恢复 A7/Stage-3B/C/K3 selector/value、缩 Action 空间、调 seed/threshold 救结果，也禁止把v8 observer字段变成SubjectVM可见的response专属credit channel。
