# Subject-NN X/Y→A→B 中性自然轨迹 observer

状态：**RECORDING_ONLY_PANEL_EXECUTED_COARSE_EXPOSURE_ACCEPTED_NO_SEMANTIC_QUALIFICATION；不构成主体能力资格。**

## 冻结合同与独立复核

- study：`SUBJECT-NN-XYAB-NATURAL-TRAJECTORY`，schema：
  `se-subject-vm-xyab-natural-trajectory-panel-v1`；独立 seeds `92101..92116`，每个
  source `512 ticks`，初始实体 `24`，最大实体 `64`。
- 复用 role-neutral seeded Bernoulli graph、普通 policy/mask/sampling/arbitration/settlement、
  ObjectiveItem capacity `4`、reference ports `(6,7,19,21)`、R4 `K=2`、ThoughtEvent
  capacity `64` / retention `48` 与 CPU backend；没有注入 `X/Y/A/B`、Goal、正确 target、
  energy value、reward、priority、selector、planner、solver 或 generic operator。
- 原始 bundle 保留在项目外：`/tmp/se-xyab-natural-panel-live.CJ1uMa`。独立复核确认
  16/16 report 自身 checksum、seed/tick/合同一致；重新运行 analyzer 后关键 aggregate
  字段一致。`aggregate_analysis.json` SHA-256 为
  `8f0ddbe616d2e357c1b9bf4b741f72f393ab3de10d5cd79b85710b44b28abd7b`。

## 结果

| 观测量 | 合计 |
|---|---:|
| identity-bound targeted candidate | 18,725 |
| unjoinable targeted candidate | 6 |
| folded different-target transition | 19（5/16 seeds） |
| negative residual → different target | 3（1/16 seeds） |
| ordinary failure → different target | 0 |
| residual joined | 17,297 |
| residual unavailable | 1,428 |
| 其中 lifecycle-marked absent / unknown absence | 1,428 / 0 |
| exact-key missing / target mismatch / key ambiguous | 0 / 0 / 0 |
| relation-bound targeted candidate | 2,626 |
| relation bridge transition | 0 |
| relation context unavailable candidate | 15,675 |
| invalid relation record | 0 |

有限随机 substrate 中确实出现少量中性 target-address variation，且有 3 条 transition 同时
带有 negative residual observer 字段。按当前治理口径，这足以记录为最低限度的粗粒度
`X/Y→A→B` 类 target-address exposure；但 residual sign 不是 value，也没有 ordinary world
failure-conditioned transition，不能升级为完整/语义 X/Y→A→B。`relation bridge transition=0`
只表示本 panel 没有观察到由显式 relation event/source/target sidecar 连接的 target
transition，不是否定 relation owner 或主体能力。1,428 条 unavailable 都由 source tick 的
lifecycle-marked absence 记录解释，没有 unknown absence；observer 没有从空、死亡、row drift
或 slot 共现猜 stable identity。

emission order / `cognition_ordinal` 仍只表示已记录的因果顺序，不新增 priority owner；本结果
不支持“输出顺序就是优先级”的主体语义结论。

## 按优先级的治理处置

- **P0（记录完整性）已关闭本轮 observer seam。** stable proposer 只经
  `policy_intent_id/intent_id → ObjectiveEvent.entity_id` 唯一 join；residual 只经 exact
  `(row, action, target, cognition_ordinal)` join；relation 只取 live working-set 显式
  `event/source/target` sidecar。缺失、歧义、stale、dead、remap、row drift、eviction、
  parent-drop 与 unjoinable 均 fail-closed，observer 不回流 runtime。
- **P1（自然轨迹与通用 owner）粗粒度现象已暴露、通用 owner 未关闭。** transition 计数可记录为
  最低限度的粗粒度 `X/Y→A→B` 类 exposure，但不能命名为完整语义链、failure recovery、
  comparison 或 solver；下一步只审查可复用的 relation consumer、Goal/residual 并存与 ordinary
  feedback owner，不实现 X/Y/A/B 专用 route，也不按命中率调 graph、capacity、ports、horizon、
  policy 或 learning。
- **P2（Goal、value、selection、深链压缩）未测试。** 必须另立能力协议并保留
  availability/permutation、memory/credit cut 与 held outcome 诊断后才可讨论；本 panel 的
  零 relation bridge 或零 ordinary-failure transition 都不是主体 negative。

## v0.241 carrier 后 compatibility/replay

在加入中性 relation provenance carrier 后，按同一冻结合同重放 16×512 source，得到
18,725 条 identity-bound targeted candidate、6 条 unjoinable、23 条 folded different-target
transition（5/16 seeds），其中 3 条带 negative residual observer 字段；ordinary failure→different
target=0，residual joined=17,297，lifecycle-marked absent=1,428，relation-bound candidate=2,487，
relation bridge=0，invalid relation=0。aggregate SHA-256 为
`fcdd76c948c54e6b3240957783dfabd62d95932de0232d4695db7ab3a09c6b27`，原正式 bundle
`/tmp/se-xyab-natural-panel-live.CJ1uMa` 与其 SHA 保持不变。该 replay 只是 compatibility/
evidence 复核，再次支持粗粒度 target-address exposure，不提升为完整语义链。

已有 R3/E2/E3/E4/E5/R5、v0.224 SHARE/pre-mask、ObjectiveItem continuation、ordered
lifecycle、旧 width-74/feedback panels 与其它窄实现继续作为 default-off fallback/control/对照；
本轮不删除、不改写、也不接入它们作为生产主体 shortcut。
