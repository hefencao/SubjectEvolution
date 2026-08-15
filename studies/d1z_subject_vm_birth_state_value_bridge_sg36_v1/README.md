# SG-36 controlled birth-state rare value bridge

SG-34 已资格化 controlled `1/48` rare **founder-state** lineage gradient；SG-35 integrated ordinary mutation 则发生在真实 newborn 上，500-tick development显示17个 non-neutral newborn mutation 中只有3个 unique entity曾进入 ordinary REPRODUCE policy eligibility。SG-36 隔离这两个实验之间唯一尚未验证的 lifecycle-state bridge。

## Development contract

- world / resource / maintenance / reproduction physics沿用SG-34；
- acquisition-positive controlled middleware仅作为与SG-34一致的诊断背景；reproduction interpretation在所有founder上exact neutral；
- world先自然运行到第 `placement` 个ordinary birth完成；
- 完成birth后 clone同一Simulation state为 `static-positive-newborn / neutral-newborn-sham / static-negative-newborn`；
- 三臂的parent、child entity id、birth tick、newborn energy/integrity/fertility、resources、population与全部历史在介入前exact；
- intervention只修改该newborn既有reproduction value scaffold，不写body state；
- topology mutation关闭，后续由ordinary inheritance保持controlled diagnostic phenotype；
- observer只沿parent→child entity id跟踪focal lineage，不写回主体；
- 每source 8个独立ordinary-birth placements；development seeds `36001,36002`；每次注入后继续300 tick。

本门不声明static-positive为correct value。static±只复用SG-34已冻结的诊断坐标，问题是SG-34 founder-state rare gradient是否在**自然 newborn lifecycle state**仍可测。development不冻结formal threshold。

## Development result

状态：`DEVELOPMENT-READY-FOR-FORMAL-BIRTH-STATE-BRIDGE`。48/48 arms、16/16 matched birth placements全部通过pre-injection full-state SHA与body-state exact guard；两个source的neutral newborn各有4/8 placements进入ordinary reproduction eligibility，实际attempt placements为4/8与3/8，因此bridge具备可测exposure。

Development方向不稳定：source-level static-positive vs neutral mean final effect约为 `+0.15495 / -0.15035`；不得据此调sign、placement或lifecycle。下一步只允许按预登记formal跨独立source判断，且必须把exposure qualification与lineage ordering分开。

## Formal gate preregistration

Formal继续每source 8个ordinary-birth placements与三臂matched-newborn contract。qualification先判exposure，再判SG-34 frozen founder-state diagnostic ordering：

- 每source neutral newborn至少3/8 placements进入REPRODUCE mask、至少2/8 placements实际attempt；至少7/8 sources满足；
- source-level effect先对8个matched placements取mean；
- `static-positive > neutral`、`neutral > static-negative`、`static-positive > static-negative`分别要求至少6/8 source方向为正且跨source mean effect `>=0.10`；
- 三项全过才资格 `QUALIFIED-FOUNDER-TO-NEWBORN-RARE-LINEAGE-GRADIENT-BRIDGE`；
- exposure不足与exposure健康但ordering失败分别冻结不同negative。

这只资格founder-state→newborn-state bridge，不资格evolved value，也不把static-positive定义为世界正确价值。formal target/seeds在下一独立commit冻结。

## Formal target frozen

Formal target 已在独立 commit 冻结为：

`protocols/targets/subject_vm_birth_state_value_bridge_sg36_v1.json`

- 8 个全新 formal seeds，与 development seeds `36001/36002` 不重合；
- 每 source 8 个 ordinary-birth placements × 3 matched newborn arms，共 192 worlds；
- 300-tick followup；
- target 同时绑定 experiment source、development report、SG-34 frozen formal assessment 与 base config SHA；
- formal gate 与上一节预登记完全一致，不根据 development 方向回调。

本地请直接整轮重跑，不需要 resume cache。唯一允许调整的是 `--max-workers` 执行并发。


## Formal result frozen

用户本地192/192 formal已由authority内assembler独立重组并JSON exact。状态：`NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT`。structural health=8/8，exposure-qualified=7/8；三条lineage ordering分别为5/8 mean `-0.014779`、4/8 `-0.006808`、4/8 `-0.021587`，均未通过。

该negative只对冻结的300-tick endpoint成立。neutral arm 64 placements中38个进入eligibility、36个attempt；26个从未eligible的placement中25个在终点已灭绝，说明early exposure并非普遍因horizon太短而等待中。但当前arm没有longer-horizon convergence证据，所以下一步只做observer-only horizon sufficiency audit，不改SG-36 formal target/lifecycle，也不增加source追门。
