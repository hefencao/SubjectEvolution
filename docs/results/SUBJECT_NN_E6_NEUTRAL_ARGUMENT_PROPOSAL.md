# SUBJECT-NN E6 中性 argument proposal 序列化受控合同结果

## 冻结身份

- study：`SUBJECT-NN-E6-NEUTRAL-ARGUMENT-PROPOSAL`
- target：`ea376c14c786ea41a3f5f8039afdd274886b197dad5b9e26277f5f9bbd3c2e84`
- conditions：`intact`、`target_cut`、`argument_cut`、`policy_action_cut`、`row_drift`、`tick_drift`
- result root：project-external
- shared-runtime change：`false`

## 结果

focused contract test 通过（`1 passed`），冻结 target 校验通过，controlled runner
通过。intact fixture 的同一 operation row（row `1`、tick `7`、cognition ordinal
`1`）包含一个 `SHARE` Action 和两个正 argument；proposal 按声明的 argument port
顺序产生两个候选序列化结果：

| proposal | argument coordinate | argument value | active candidates per materialization | E4 exact bind | wrong-argument cut |
|---:|---:|---:|---:|---|---|
| 1 | `0` | `0.5` | `1` | `matched` | `no_matching_emission` |
| 2 | `2` | `0.25` | `1` | `matched` | `no_matching_emission` |

`target_cut` 为 `missing_target_provenance`，`argument_cut` 为 `argument_missing`；
`policy_action_cut` 的两个 proposal 均为 `policy_action_mismatch`；`row_drift` 与
`tick_drift` 的两个 proposal 均分别 fail-closed。报告中的
`winner_selection`、`candidate_comparison`、`policy_action_override`、跨 row/tick
拼接和 observer accounting 回流均为 `false`。

## 解释边界

该结果只支持一个 study-local controlled 中性合同：同一 operation row 的多个正
argument 可以按结构声明顺序逐个序列化，并保持每次只有一个候选以及既有 E4 exact
binding。它不新增 shared-runtime owner，也不证明 natural producer、natural joint
exposure、E6 lifetime learning、candidate comparison/selection、跨代 lifecycle
selection 或催化筛选资格；不得把 controlled proposal enumeration 回写为主体能力。

因此，v0.264 记录的 natural producer/co-exposure 缺口仍然存在，催化筛选继续
`HOLD`。任何 shared-runtime route 都必须另立 mechanism-admission，并独立说明
ordinary consequence、lifecycle、checkpoint 与非 selector 边界。
