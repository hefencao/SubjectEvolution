# SG-03：Target drain 与 source history 隔离边界

固定 target-drain 合同解决了上一轮“transaction prepared 但没有 ledger entry”的问题：三个 source 都能选到实际 commit/reservation。然而等待 target 空闲并不会清除 earlier guarded-live/control treatment 对后续世界与 proposal 的影响。12307/12308 的 late source 因先前 temporary-write exposure 已产生 source delta 分叉。

因此 source 资格必须同时区分：

1. target admission availability；
2. ledger-backed commit；
3. pre-source branch-history isolation；
4. source proposal control/live exactness。

前两项通过不代表后两项通过。下一轮不得根据本轮 tick 34/10 结果调整 admission window，也不得重新选择 source。
