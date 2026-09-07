# F heldout cardinality source-first review v1

v0.827 source-first review。比较 original 4-way simultaneous、multi-tick accumulation、single-target serial gating、two-target swap 与 four-target balanced 2×2 cue-class paired swap。

选择的2×2方案保持4个全新heldout identity、ordinary `partner_samples=4`、owner+4 working-set capacity和每clone最多1个world action不变；三种非Y cue全部做预声明pair family，每个family用同一identity/position的A/B分区交换Y/Z cue+private capacity。目标是让固定identity/slot偏好无法同时通过两种orientation，同时避免把F降级成single-target SHARE gating。
