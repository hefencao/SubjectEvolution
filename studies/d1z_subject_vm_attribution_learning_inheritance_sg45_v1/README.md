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

## development v1 probe correction

首次16-record执行发现 `child-write-cut` retained edge 8/8 exact0，但 physical pre/post gain漂移。根因是SG-45 helper误给pre/post probe使用不同namespace，破坏了SG-38原本的paired随机日程。v1冻结为 `DEVELOPMENT-INVALIDATED-UNPAIRED-PROBE-SCHEDULE`，不得解释为inheritance failure。修正只让同一subject/world/recoding的pre/post probe复用同namespace；不改任何scientific参数或birth/training路径。

## development-ready execution

远端v2只原子完成3/16后出现runtime吞吐失真，partial records不进入evidence。scientific contract不缩减；本地operator使用fresh subprocess、`/tmp` scratch和独立stderr日志，16/16后才assemble。
## development v2 result

用户本地16/16 records已回收，frozen authority assembler独立重组与上传report byte-exact。8/8 birth/reset/structure/write-cut ownership组合健康；child physical relearning 8/8过 `0.20` floor，causal edge 7/8过 `0.25` floor。唯一未过为 `45001 / exposure-causal / signal-contained` edge=`0.216594`，但physical gain=`0.25`且其余ownership gates全过。状态冻结为 `DEVELOPMENT-MIXED-RELEARNING-STRENGTH-BIRTH-SEMANTICS-HEALTHY`：不调floor、不补训练；下一步用全新8-source formal判断跨source稳定性。

## formal preregistration gate

Formal只判断 development 已经暴露的跨source稳定性，不修改birth或learning owner。8个全新source × 2 child causal worlds × 2 recodings × intact/write-cut = 64 records。每source四个 intact combination必须同时满足：parent birth前确有learned content、structure exact inherited、child learned delta / dynamic eligibility / ThoughtEvent history exact reset、child physical causal ground truth健康、child causal edge `>=0.25`、physical gain `>=0.20`；matched child-write-cut retained edge / behavior gain exact0。最终要求 `7/8` source。

该gate复用SG-44 causal floors，不按SG-45 development唯一 `0.216594` 弱组合回调。positive最多资格 non-Lamarckian inheritance of attribution-learning capacity，不资格 ecological/catalytic selection或acquired-content inheritance。
