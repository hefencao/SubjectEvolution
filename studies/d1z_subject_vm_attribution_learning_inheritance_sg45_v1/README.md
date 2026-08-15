# SG-45 non-Lamarckian attribution-learning inheritance bridge

SG-44 已资格 bounded distributed ThoughtEvent attribution。SG-45 不增加 prediction/generalization/topology layer，也不直接进入 ecological selection；它先关闭 birth/inheritance 边界。

## Owner boundary

- lifetime `node_learned_bias_delta / edge_learned_forward_gate_delta` 是 phenotype state，普通 birth reset；
- Subject Graph base structure 与 plasticity participation 由普通 `SubjectVMRuntime.inherit_births()` 继承；
- legacy knowledge residual 与 SubjectVM action residual 禁止并行，不重新启用；
- F1 已有 heritable learning structure + lifetime plasticity mechanism，但 selection direction尚未资格。

## Development

新 seeds `45001/45002`。每条 record：parent先在 child target 的**相反 causal world**训练48 episodes；随后普通 SubjectVM birth owner将parent structure复制到child。必须 exact 审计：structure inherited、learned delta=0、dynamic eligibility=0、ThoughtEvent history=0。然后 child 在自己的相反world训练48 episodes。

两套 Action recoding均跑；arms为 `intact` 与 `child-write-cut`。intact child必须重新达到 SG-44 基本 causal edge/physical floor；write-cut必须 retained edge/behavior gain归零。

本门若通过，只资格“可遗传学习能力 + 不遗传具体 learned causal content + 子代自行重学”的 non-Lamarckian bridge。它不资格 ecological/catalytic selection，也不授权 learned-content genetic copy。
