# COMM-C4 v1：generic shuffle 操作不足

C4 v1 使用 6 个新 seed、每 seed 12 对 sender/receiver，比较 receiver-current-visible 与 sender-only-asymmetric 两种任务需求。完整通信链为 ThoughtEvent recall → C3 sender projection → physical direct SignalEvent → C1 receiver ingress → existing receiver Subject Graph → real categorical policy action。

结果未资格：reactive 六臂均为 `1.0`，asymmetric intact 为 `1.0`，zero-content、transport-cut、receiver-cut 和 no-direct 均为 `0.5`，但 generic deterministic cross-subject shuffle 仍为 `0.8333333333`。因此冻结的 intact-minus-shuffle `>=0.25` 与所有 control `<=0.75` 门失败。

这不是 runtime communication path 失败。sender projection 等成本、intact physical transport、transport/receiver/no-direct cuts 都精确。失败边界是：对只有两个 carrier 幅值的 12-pair 面板，generic hash/cyclic shuffle 不保证破坏每个 sender 的 own-cue content。

不得事后降低门、调整 `1.82/2.0` carrier、改变 `1.91` receiver threshold，或把 intact/cut 的局部证据描述为完整 C4 通过。后续只能重新预注册 control manipulation。
