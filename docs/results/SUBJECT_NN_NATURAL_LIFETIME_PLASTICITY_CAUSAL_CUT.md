# SUBJECT-NN natural lifetime ordinary plasticity causal cut

状态：**COMPLETE_BOUNDED_NATURAL_ORDINARY_PLASTICITY_CAUSAL_CUT**；不构成
E6 causal learning、natural target+argument producer qualification、跨代
lifecycle selection 或催化筛选资格。

## 冻结身份

- study：SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT
- target：a76438456fb333923a342e90cc33b99649acf9e27f22f602364c873ca72dd377
- panel：91201..91208；每个 source 128 ticks；intact / feedback_plasticity_cut
- panel report：9536e214d253551157a824d89194df5ed3c450bc0bacffebd3a8eb14b7125284
- raw result root：project-external

## 结果

两臂使用相同 seed 与 role-neutral graph initializer。cut 保留 ordinary feedback
ingress 和 enabled 配置，只在已有 execute_activation 边界关闭
enable_feedback_plasticity_writes。

| seed | initial graph | intact node / edge updates | intact applied L1 | first trajectory divergence tick | pair identified |
|---:|:---:|---:|---:|---:|:---:|
| 91201 | same | 986 / 1415 | 70.89528572000563 | — | no |
| 91202 | same | 63 / 567 | 19.100067177787423 | 48 | yes |
| 91203 | same | 0 / 0 | 0.0 | — | no |
| 91204 | same | 333 / 2712 | 147.34640908712754 | 16 | yes |
| 91205 | same | 0 / 0 | 0.0 | — | no |
| 91206 | same | 108 / 107 | 3.355251019820571 | 87 | yes |
| 91207 | same | 0 / 0 | 0.0 | — | no |
| 91208 | same | 144 / 969 | 16.160706941736862 | 16 | yes |

- graph identity：8/8 pair exact；
- cut zero-write：8/8 pair exact，cut 的 node/edge update 与 applied L1 均为 0；
- intact ordinary plasticity update：5/8 source；
- candidate signature 或 stable active entity trajectory divergence：4/8 source；
- 同一 source 同时满足 intact update、cut zero-write 与 trajectory divergence：4/8。

## 解释边界

该 panel 支持：已有 ordinary graph-owned feedback plasticity 在部分自然 source
上对后续记录层 trajectory 存在可由同源 write cut 识别的因果贡献。只观察到
parameter update 而没有 paired trajectory difference 的 source（例如 91201）不
被算作 causal contribution；没有 ordinary update 的 source（91203、91205、91207）
也不被改写为 negative learning。

该结果不支持：

- E6 emission carrier 的自然 target+argument producer/co-exposure；
- E6 carrier consumption 或 emission learning；
- Goal、value、reward、candidate comparison/ranking/selection；
- ordinary-consequence cross-generation lifecycle selection；
- natural X/Y→A→B、solver、planning、generalization、topology 或催化资格。

自然 producer 门仍由 v0.264 的 exact joint shape 0/15,861 卡住，跨代
lifecycle selection 本轮没有测试；催化筛选继续 HOLD。该结果不回写 alignment
owner，也不授权把 observer accounting 回流主体。
