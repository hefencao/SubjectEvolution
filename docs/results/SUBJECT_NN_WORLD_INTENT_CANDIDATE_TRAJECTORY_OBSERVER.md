# Subject-NN World-Intent neutral candidate trajectory observer

状态：**RECORDING_ONLY_OBSERVER；无主体能力资格结论。**

## 冻结输入

- control：`SUBJECT-NN-WORLD-INTENT-OBJECTIVE-ITEM-EXPOSURE`，input width 74；
- treatment：`SUBJECT-NN-WORLD-INTENT-FEEDBACK-TARGET-SWITCH`，input width 86；
- 每组 16 seeds（`92001..92016`），256 ticks，24 initial entities，max 64；
- ObjectiveItem capacity 4、reference ports `(6,7,19,21)`、R4 `K=2`、ThoughtEvent capacity 64 / retention 48；
- graph/world 仍是 seeded role-neutral Bernoulli graph 与普通 world owners；没有 X/Y/A/B、Goal、correct target、reward 或 selector 注入。

## observer 合同

`studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_candidate_trajectory.py`
同时保留 ordinary 与 non-ordinary graph candidate。它只用 candidate 的显式
`policy_intent_id`/`intent_id` 与同 tick ObjectiveEvent 的唯一 stable `entity_id` join；
residual 只做唯一 `(row, action, target, cognition_ordinal)` sidecar 匹配。缺失/歧义不从 dense
row、owner row 或 slot 猜测。重复同 target 折叠成 episode，target 生命周期未知另列 follow-up。
分析器 v2 还把 residual unavailable 拆成 source tick 无 sidecar、exact key 缺失、target
mismatch 与 exact key 歧义；这些类别仍是 observer 记录，不回写 runtime。

## 结果

| 量 | width-74 control | width-86 feedback | 合计 |
|---|---:|---:|---:|
| identity-bound targeted candidates | 9,134 | 8,297 | 17,431 |
| unjoinable targeted candidates | 3 | 3 | 6 |
| folded target transitions | 12 | 4 | 16 |
| proposers with transitions | 2 | 2 | 4 |
| negative residual → different target | 0 | 0 | 0 |
| ordinary failure → different target | 0 | 0 | 0 |
| residual sidecar unavailable | 976 | 909 | 1,885 |

`residual sidecar unavailable` 的 v2 原因计数如下：

| 原因 | width-74 control | width-86 feedback | 合计 |
|---|---:|---:|---:|
| source tick 无 residual sidecar | 976 | 909 | 1,885 |
| exact key 缺失（sidecar 非空） | 0 | 0 | 0 |
| target mismatch | 0 | 0 | 0 |
| exact key 歧义 | 0 | 0 | 0 |

这说明有限 substrate 已有少量 graph target 地址变化迹象，但没有可识别的 failure/residual
约束链；现有报告中的 1,885 条 unavailable 都表现为该 source tick 没有 residual sidecar，
而不是 exact row/action/target/ordinal 错绑或重复。报告没有同时记录造成 sidecar 缺失的
具体 lifecycle 事件，因此不能把它直接归因为 birth/death；这把后续治理收窄为 producer/
lifecycle recording seam，而不是新增 identity owner。所有结果都是 observer-side，未向
SubjectVM、world、policy、arbitration、settlement 或 learning 回流。

## 解释边界

target transition 不是 Goal、candidate comparison、priority、solver、planning、value、
selection、trajectory compression 或自然 `X/Y→A→B` 资格；零 negative-residual transition
也不是自然能力 negative。现有 one-latest、R3/E2/E3/E4/E5/R5、v0.224、provenance、ordered
lifecycle、ObjectiveItem continuation/feedback-context 与旧 target-switch control 均保留为
fallback/control/对照。
