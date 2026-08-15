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
