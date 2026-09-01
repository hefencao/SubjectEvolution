# SUBJECT-NN source-recall static-preconditioned natural mediation

状态：**conditional panel censored before causal root**。

v0.421 frozen target在clean prereg commit后执行12 fresh world pairs（24 arms，512 ticks/arm，12,288 steps），3个treated structures均来自outcome-blind static reader→writer→future-readback precondition screen。结果12/12 pair均为`CENSOR_NO_EXACT_DESIGNATED_READER_DUE_MATCH`；0/12进入designated eligibility causal divergence，因此write/readback阶段没有资格判失败。

raw-only posthoc显示17,046 treated activation records中整个source↔recall match block非零为0，而designated reader due共10,053次。S2/S3同时存在2,666 ordinary feedback-write records与872 designated-locus learned-change records，说明writer/learned-state machinery并未停止。全部world均有大量Objective events和selected recall。当前断点是treated-owner-local ObjectiveItem source ↔ Shared Recall identity exposure，不是learner/readback owner缺失。

冻结身份：target=`da384460…5aa1a`；panel=`2396586d…6206`；panel file SHA=`6f05f1f1…d5c4`；raw manifest-set=`863d39ca…0faf`。下一步仅允许zero-Simulation source-first/frozen-raw review；不允许rerun、horizon extension、structure/world replacement、人工match、Selection/V7或新机制。
