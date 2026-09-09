# SubjectEvolution 当前项目状态

版本：**0.292.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

v0.978 已完成 v0.977 post-H128 heldout identity lifecycle gap 的source-first机械修复资格化；没有执行fresh replacement H128，也没有shared runtime改动。

选择方案：**remote heldout + 每episode task-blind existing `_protect()` + neutral storage/store**。不全局关闭mortality/reproduction，不在post重建新identity，不新增runtime lifecycle owner。

full128 development guard使用16个非formal 978-series units，实际执行2048 steps。结果：heldout stable entity+subject exact checks **10240/10240**，final alive 16/16；donor partner observation leak=0、working-set leak=0、field leak=0、training surface failure=0。

artifact：`studies/cognition_structured_field_ef_heldout_identity_lifecycle_review_v1/review.json`，canonical `2b94237ca589eb803f0e7ebcca85c1a36c2d3e287c4169aab657d6b724010781`，facts 15/15、contracts 12/12。

v2 consumed root/seeds仍永久禁止复用；9个partial raw继续禁止D分类/pooling。

active：`REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_HELDOUT_IDENTITY_LIFECYCLE_AFTER_V2_INVALID_SOURCE_FIRST`

next：`PREREGISTER_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_V3`

fresh v3若冻结，必须继续v0.975 source、warmup0、same-tick F lifecycle、instance-local reliable observation，并新增remote-heldout preservation；preexec必须真实跑满16 units×128 tick的lifecycle guard后才能freeze target。transfer/G/fitness/Selection继续HOLD。
