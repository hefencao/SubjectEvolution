# SG-11G8 oracle exposure isolation

G8 是 **downstream component oracle**，不是主体能力实验。它在冻结 G4 forward 后克隆同一起点：natural arm 原样运行；oracle-exposure arm 只在 reversal terminal policy 已经产生 logits 以后，把 world Action 干预为已知 reversed-correct Action，并把该 Action 在同一 logits 下的 categorical score 提交给现有 sampled-policy eligibility。hidden Thought-period Action、eligibility decay、feedback modulation、temperature、learning rate 与 24-episode horizon 全部不变。

如果 formal 中 natural 继续复现 G4 negative，而 oracle arm 在无 oracle 的 post evaluation 中达到 reversal gate，则只允许结论：**有效 alternative-Action exposure 对现有 downstream learning loop 是因果充分的 component 条件**。不得把 oracle 当成主体自主 exposure/attribution 能力。
