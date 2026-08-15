# SG-37 newborn-state horizon sufficiency formal observer

状态：`OBSERVER-HORIZON-STABLE-SG36-BOUNDARY`

## 冻结身份

- project version：`0.193.0`
- formal target：`protocols/targets/subject_vm_birth_state_horizon_audit_sg37_v1.json`
- panel：8 source × 8 ordinary-birth placements × 3 matched arms = 192 worlds
- checkpoints：300 / 450 / 600 tick after the same ordinary newborn injection
- report SHA-256：`0bad1ef66011e98004c25bd993c7fe7600137ef3f9888c70c3b6f0eaba80c86a`
- execution SHA-256：`6bd671e6b9ae5a03c54c526af7157cfa1d0c76ba639e54e8e3543c537ff42ba6`
- checkpoint-300 exact arms：192/192
- checkpoint-300 source report：与 frozen SG-36 formal exact

用户本地 192/192 extended worlds 已回收；authority 内 frozen target verifier 通过，并由同一 assembler 独立重组，上传 report 与重组 report byte-exact。

## Formal stability lens

SG-37 事前只允许复用 SG-36 的 exposure + `6/8 source + mean paired log effect >= 0.10` gate 作为 horizon stability lens；不定义新的 value qualification 门。三个 checkpoint 的 SG-36 gate status 都保持：

`NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT`

| checkpoint | exposure-qualified sources | static+ > neutral | neutral > static- | static+ > static- |
|---:|---:|---|---|---|
| 300 | 7/8 | 5/8, mean `-0.014779` | 4/8, mean `-0.006808` | 4/8, mean `-0.021587` |
| 450 | 7/8 | 4/8, mean `+0.001811` | 5/8, mean `+0.043363` | 5/8, mean `+0.045174` |
| 600 | 7/8 | 3/8, mean `-0.007776` | 6/8, mean `+0.072493` | 5/8, mean `+0.064717` |

因此正式 observer status 按预登记合同冻结为：

`OBSERVER-HORIZON-STABLE-SG36-BOUNDARY`

## 更细的解释边界

“stable”只表示 **SG-36 的 strong-gate boundary 在 300→600 tick 没有跨门**，不是说每个 survivor lineage 的 effect 不随时间变化。development 中 placement 7 的局部排序曾显著反转；full panel 中 source-level effect 也有换符号与幅度漂移。例如 `static+ > static-` 从300到600有5/8 source换符号，source-level mean absolute drift约0.134。

但这种局部 drift 没有在 full 8-source panel 上汇聚成新的稳定 ordering；到600 tick仍没有任何三条 frozen contrast 过完整门。neutral exposure 仅从300 tick 的38/64 placements增加到600 tick 的39/64，说明继续单纯延长 horizon 也几乎不增加 newborn selection exposure。

所以合法结论是：**SG-36 的 bounded newborn-state selection negative 对延长至600 tick 的正式 gate boundary 稳定；reproduction-value newborn task 本身仍缺 source-independent lineage gradient。**

## 不资格内容

本结果不资格：

- 任何 world-correct static sign；
- evolved value formation；
- “所有 lineage effect 已数值收敛”；
- 具体 newborn provisioning / maintenance / resource owner；
- 通过继续延长到900/1200 tick来 rescue 当前 reproduction-value task。

下一合法动作必须回到 `v0.193_主体图统一能力实验重新对齐` 的 value-system 根问题，重新审查是否还应让一个晚生命周期、低 newborn exposure 的 reproduction-cost fact 继续代表 integrated endogenous value formation。
