# SG-36 newborn-state rare value bridge formal

状态：`NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT`

## 冻结身份

- project version：`0.193.0`
- formal target：`protocols/targets/subject_vm_birth_state_value_bridge_sg36_v1.json`
- formal panel：8 source × 8 ordinary-birth placements × 3 matched arms = 192 worlds
- follow-up：每个真实 newborn 注入后 300 tick
- report SHA-256：`f4f31d2dc727c68b629874206024cb8716fd06706396f744764c508091a9597c`
- assessment SHA-256：`d703f7e8de1df54f0a3c8525b482c78bf24bc92ed9b745bc08504e74e24993a5`

用户本地 192/192 world 已回收；authority 内冻结 target verifier 通过，并由同一 assembler 对全部 arm 独立重组，report / assessment 与上传结果 JSON exact。

## 正式结果

结构健康 8/8 source。neutral newborn exposure qualification 7/8 source，恰好达到预登记门；唯一 exposure 未资格 source `1762359303` 为 eligible placements=2/8、attempt placements=2/8。

冻结 lineage ordering：

| comparison | positive sources | mean paired log effect | result |
|---|---:|---:|---|
| static-positive > neutral | 5/8 | `-0.014779` | fail |
| neutral > static-negative | 4/8 | `-0.006808` | fail |
| static-positive > static-negative | 4/8 | `-0.021587` | fail |

因此在预登记 300-tick newborn-state bridge 下，SG-34 founder-state diagnostic ordering **没有稳定保持到 final lineage**。

## 规模 / horizon 解释边界

本 formal 的名义规模足以执行冻结的强稳定梯度门，但有效 birth-event exposure 不是 64/64：neutral arm 中 38/64 placements进入过 REPRODUCE eligibility、36/64 placements实际尝试；三个 placement-level contrast 只有约26～31/64为非零。因此该 formal negative 的合法含义是“强、跨 source 稳定 selection gradient 未资格”，不是精确证明零效应。

300 tick 对 early newborn exposure / extinction 已相当长：约75个 reproduction/acquisition opportunity 周期。neutral arm 的26个从未进入 reproduction eligibility 的 placement 中，25个在300 tick终点已灭绝；这部分不能简单靠把终点延后恢复 exposure。

但现有 frozen arm 只保存 300-tick final endpoint，没有证明**已经建立后代的 survivor lineage**在300 tick时其相对 fitness 已经收敛。因此在把本结果外推为“newborn-state selection substrate 长程无梯度”之前，下一合法动作是 observer-only horizon sufficiency audit：保持同 seed / placement / arms / world / lifecycle，不调 selection，只检查延长 follow-up 后 source-level contrast 是否稳定。

## 不资格内容

本结果不资格：

- world-correct static sign；
- evolved value formation；
- 300 tick 之外的 long-horizon bridge failure；
- newborn provisioning / resource / maintenance 等具体 lifecycle owner。

不得通过提高 newborn energy、mutation rate、改变 gate 或补 source 来救当前 formal。
