# SG-11G8 oracle exposure isolation

G8 是 **downstream component oracle**，不是主体能力实验。它在冻结 G4 forward 后克隆同一起点：natural arm 原样运行；oracle-exposure arm 只在 reversal terminal policy 已经产生 logits 以后，把 world Action 干预为已知 reversed-correct Action，并把该 Action 在同一 logits 下的 categorical score 提交给现有 sampled-policy eligibility。hidden Thought-period Action、eligibility decay、feedback modulation、temperature、learning rate 与 24-episode horizon 全部不变。

如果 formal 中 natural 继续复现 G4 negative，而 oracle arm 在无 oracle 的 post evaluation 中达到 reversal gate，则只允许结论：**有效 alternative-Action exposure 对现有 downstream learning loop 是因果充分的 component 条件**。不得把 oracle 当成主体自主 exposure/attribution 能力。

## Formal result

冻结 G4 8-source panel 的 formal shard 已全部完成并由 strict assembler 组装。natural arm 与 G4 的 forward/reversal 关键指标逐项最大绝对差为 `0.0`。完整 source qualification=`7/8`；`16/16` oracle recoding scheme 均通过 oracle reversal gate。oracle post-reversal probability=`0.8242077688～0.9241297607`，reversal gain=`0.6929515967～0.9154112576`，oracle phase 中 intervention 前 ordinary terminal sample correct fraction=`0.4097222222～0.6284722222`。

正式状态：`QUALIFIED-ORACLE-EXPOSURE-SUFFICIENCY-COMPONENT-BRIDGE-NOT-AUTONOMOUS-EXPOSURE`。唯一未通过完整 source gate 的 seed `279780215` 是其 `move-resource-social` forward source health 低于预注册 G4 门；其 oracle reversal 本身仍通过。

该资格只说明：有效 reversed-correct terminal Action exposure 对 unchanged graph-native downstream lifetime-learning loop 是因果充分的 component 条件。它不资格 autonomous exposure/reversal，也不授权 oracle/fixed exploration temperature/forced exploration。
