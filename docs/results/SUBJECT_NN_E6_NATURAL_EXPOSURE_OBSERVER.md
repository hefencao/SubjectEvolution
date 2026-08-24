# SUBJECT-NN E6 natural exposure observer

状态：**RECORDING-ONLY / NOT QUALIFIED**

## 冻结身份

- study：`SUBJECT-NN-E6-NATURAL-EXPOSURE`
- target：`1cfc14573b5940eca919b0df9969cb3d96728795763f987fbf9413c58f8f0bae`
- panel：`91001..91008`，每个 source `64` ticks，8 个独立 source
- base observer：`SUBJECT-NN-WORLD-INTENT-NATURAL-OBSERVATION`
- runner：只开启既有 `bounded-per-match-emission-credit-lifecycle-v1`，并把 runtime accounting 作为 observer sidecar 记录；没有 shared-runtime 改动、答案注入、Goal/value/reward、selector/comparator 或 observer 回流。

## 面板结果

| 观察量 | 总数 |
|---|---:|
| candidate emissions | 5,770 |
| addressed candidates（`target_entity_id != 0`） | 471 |
| candidates with non-negative argument coordinate | 1,462 |
| same candidate with target **and** argument | 0 |
| ordinary targeted routes | 59 |
| ordinary targeted successes / failures | 49 / 10 |
| `missing_context` | 7,601 |
| `missing_target_provenance` | 4,141 |
| `no_matching_emission` | 40 |
| `not_comparable` | 223 |
| E6 `matched` / `staged` / `consumed` | 0 / 0 / 0 |
| ordinary feedback updated nodes / edges | 510 / 1,441 |

所有 lifecycle drop counter 均为 0；这是因为没有形成可 stage 的 matched subset，不是 lifecycle drop 通过后的消费证据。`recording_only=true`、`natural_capability_qualification=false`、`observer_accounting_feed_back=false`，candidate selection/ranking 未发生。

## 边界解释

现有 E4 exact binding 对每个 settlement 要求同一 row 同时具备非零 `target_entity_id`、非负 `argument_coordinate` 和非零 finite residual。面板中 target-only 与 argument-only candidate 完全没有交集，因此 `matched=0` 是自然 substrate 没有形成联合 evaluation context 的证据；不能解释为 E6 learning negative，也不能作为 selection negative。

已有普通 feedback 更新只说明原有 ordinary feedback 路径在运行，不是 E6 carrier consumption 或 emission learning。该 panel 也不测试 Goal、value、candidate usefulness、comparison、lifecycle selection 或催化筛选。

## 决定

催化筛选保持 `HOLD`。下一合法科学动作是另立 source-first / parameterized world-intent evaluation contract，使 ordinary world 能自然产生可审计的 target+argument 联合 context；随后还必须分别证明 neutral E6 exposure、主体 lifetime learning 以及客观生命周期 selection。不得放宽 E4 join、把 observer 字段回流、或用 selector/Goal/reward 制造匹配。

完整 raw panel 位于项目外的 operator result root；本文件只保留可重建判断所需的冻结身份、汇总数字和解释边界。
