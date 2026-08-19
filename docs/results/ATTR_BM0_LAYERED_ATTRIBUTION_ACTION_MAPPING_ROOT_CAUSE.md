# ATTR-BM0 layered attribution final-Action mapping root-cause audit

状态：`POSTHOC_ROOT_CAUSE_SUPPORTED`。本审计只解释 frozen ATTR-LQ0 negative，**不得重判 LQ0**。

## 审查起点

ATTR-LQ0 的 frozen development panel 是 8 个 fresh sources，5/8 qualified；73604、73605、73607 都只失败 `paired_physical_reweight_positive`。这意味着需要区分两个命题：

1. learned early/late credit 是否真的进入最终 sampled-policy Action；
2. 24 次 Bernoulli paired physical learned-path effect 的四项差值是否也必须跨 causal world 保持严格正的 reweight。

原始 SG-44 的 physical reweight 是训练前后 ordinary physical behavior gain 的 world-relative reweight；LQ0 新增的则是 **same-trained-model learned-path ablation effect magnitude** 的 world-relative reweight。二者不是同一个统计量，后者也不是“learned credit 已进入 Action”的数学必要条件。

## Source-first decomposition

审计没有修改 shared runtime。对每个 LQ0 failed recoding 重新按 frozen `training_episodes=96` 训练 intact arm，然后在**同一 trained state、同一 deterministic probe tick**上构造：

- intact；
- ordinary learned edges cut；
- internal learned edges cut；
- ordinary+internal learned edges both-cut。

直接读取 existing `PolicyDecision` 的 `genetic_logits / knowledge_logits / subject_vm_logits / final logits / mask`，并记录 contained-vs-exposed Action pair margin 与 exact categorical probability。该 readout 不把 probe answer 输入主体，也不改变 Action owner。

## Frozen failed recodings

| source | recoding | frozen paired physical reweight | combined learned reweight | final-policy learned margin reweight | exact contained-probability reweight |
|---|---|---:|---:|---:|---:|
| 73604 | signal-contained | 0.000000 | +0.342551 | +1.370204 | +0.127559 |
| 73605 | signal-contained | 0.000000 | +0.346265 | +1.385060 | +0.041984 |
| 73607 | rest-contained | -0.250000 | +0.316707 | +1.266827 | +0.110658 |

三项 failed recoding 均同时满足：

- final policy identity `final = genetic + knowledge + SubjectVM` 到数值容差内 exact；
- both-cut 后 REST/SIGNAL 的 SubjectVM pair margin exact-zero；
- ordinary/internal learned final-margin decomposition additive；
- combined learned reweight 为正；
- learned contribution to final Action logit-margin reweight 为正；
- exact full-policy contained-action probability reweight 也为正。

73604 的 exposure-causal 两 stage 已处于约 `0.992` contained propensity 附近，73607 也存在 `0.90~0.98` 级别的近饱和 propensity。因此再对每格仅 24 次同随机数 Bernoulli physical effect 求均值、随后做四项差值，可能得到 `0` 或负号，即使底层 continuous Action mapping 方向完全正确。

## Root cause

LQ0 的负结果仍然是有效 frozen 结果：它没有达到自己预注册的 gate，不能删除 gate 后重判。但 source-first 审查排除了“learned-credit → final Action mapping owner 缺失/断路”解释。

更准确的根因是 **qualification claim / measurement identifiability 过强**：CI0 paired observer适合回答“同一训练态清零 learned path 是否改变行为”和 exact-zero control isolation；它不应额外承担“不同 causal worlds 的 finite-sample learned-path marginal-effect magnitude 必须严格排序”的能力命题。近饱和 policy 下，这个四项 Bernoulli 差值不是 distributed attribution 能力的必要后果。

因此：

- 保留 ATTR-LQ0 `5/8 NOT_SUPPORTED`；
- 保留 CI0 paired per-world causal behavior / exact-zero controls；
- 不新增 owner/selector/Q/value/planner/memory/topology；
- 新建 ATTR-LQ1，以 **combined learned stage reweight + final sampled-policy learned logit-margin reweight + per-world paired physical causality** 分别覆盖 credit、Action mapping、physical manifestation；
- 24-draw cross-world paired-effect magnitude reweight 继续输出为 observer，不再作为新 claim 的 gate。

机器证据：`studies/d1z_subject_vm_layered_attribution_action_mapping_abm0_v1/frozen/action_mapping_audit.json`。
