# SG-37 SG-36 horizon sufficiency observer

本门不增加 selection pressure、source 或 newborn 资源，也不重新资格 value bridge。它只回答：SG-36 的 300-tick endpoint 是否足以代表同一 matched-newborn world 的更长 lineage outcome。

合同固定：

- 完全复用 SG-36 frozen formal 的 8 seeds × 8 placements × 3 arms；
- 每个 world 从同一 ordinary newborn injection 继续到 600 tick；
- observer checkpoints=`300 / 450 / 600`；
- 300 checkpoint payload 必须与用户本地 SG-36 frozen arm JSON exact，否则该 extended world 作废；
- 300 source report 必须与 frozen SG-36 formal report exact；
- 每个 checkpoint 只重用 SG-36 原 exposure + `6/8 + mean>=0.10` gate 作为 stability lens，不定义新 value qualification threshold；
- 三个 checkpoint 的 SG-36 gate status 一致时冻结 `OBSERVER-HORIZON-STABLE-SG36-BOUNDARY`，否则 `OBSERVER-HORIZON-SENSITIVE-SG36-BOUNDARY`。

即便 stable，也只说明 300-tick SG-36 bounded conclusion 对延长到600 tick 稳定，不资格 evolved value。即便 sensitive，也只说明 SG-36 endpoint 需要更长正式 horizon，不允许同时改 lifecycle/gate/source。


## Development diagnostic

在不改变合同的情况下，先完成 frozen formal seed `1762359303` 的两个 matched placements：placement 0（三臂早期灭绝）与 placement 7（neutral 在SG-36中有61次eligibility/6次attempt）。6/6 extended arm 的300 checkpoint均与用户本地SG-36 frozen arm JSON exact。

placement 0 的三条paired effect在300/450/600均为0；placement 7 则显著 horizon-sensitive：`static+ vs neutral`=`+0.09135 → -0.00778 → -0.28013`，`neutral vs static-`=`-0.07411 → +0.02317 → +0.71545`，`static+ vs static-`=`+0.01724 → +0.01538 → +0.43532`。

因此300 tick对早灭绝路径足够，但对已建立后代的survivor lineage **尚未资格为充分endpoint**。development不改变SG-36 formal negative；下一步必须跑完整8-source horizon audit，不能用这一个placement选择更长sign/winner。


## Full audit target frozen

正式target：`protocols/targets/subject_vm_birth_state_horizon_audit_sg37_v1.json`。规模固定为8 SG-36 formal seeds ×8 placements×3 arms=192 worlds，checkpoints=`300/450/600`，max follow-up=600。target内嵌192个frozen SG-36 300-tick payload canonical SHA；每个extended arm在300 tick必须逐hash exact，并且assembled 300 source report必须与frozen SG-36 report exact。

运行采用fresh-process整轮重跑；不提供resume cache。SG-37只用SG-36原gate作为horizon stability lens，不改gate也不资格新能力。

## Formal result frozen

用户本地 192/192 extended worlds 已回收，authority assembler 独立重组与上传 report byte-exact。正式状态 `OBSERVER-HORIZON-STABLE-SG36-BOUNDARY`。300/450/600 三个 checkpoint 的 frozen SG-36 gate status 都为 `NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT`；600 tick 三条 contrast 分别为 3/8 mean `-0.007776`、6/8 mean `+0.072493`、5/8 mean `+0.064717`，无一通过完整 `6/8 + mean>=0.10` 门。

该 stable 只指 formal gate boundary，不表示局部 lineage effect 完全不漂移；full panel 的 drift 未形成新的 source-independent ordering。neutral exposure 从300 tick 38/64仅增至600 tick 39/64，因此不再授权继续延长 horizon rescue 该 reproduction-value newborn task。详见 `docs/results/SG37_NEWBORN_STATE_HORIZON_FORMAL.md`。
