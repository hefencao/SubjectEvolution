# SubjectEvolution 当前项目状态

版本：**0.292.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

v0.981 已完成v3唯一F4 post-H128 invalid的source-first归因。没有复用979 formal root/seeds，没有pool/assess 15个v3 raw，没有shared runtime修改。

机械结果：working-set `entity_reference_capacity=5`，slot0为owner，因此只有4个external slots；F heldout恰需4个identity `[9,10,11,12]`。普通selected ThoughtEvent provenance仍会通过production `record_entity_references()`写入同一owner，满容量时按oldest external slot eviction。

非formal development seed `981420005`复现F ordinal4：128 H128 +8 post readout全部完成；8/8 post arms surface drift，额外reference稳定是training entity6，被挤掉的heldout覆盖9/10/11/12；learned-delta L1=0.0。artifact facts 18/18，canonical `5739256b4b9adf9a6deb96113587b5e29bc7748b718b6078a1bb8ed6f8b31a1b`。

因此拒绝为实验扩shared reference capacity、屏蔽production provenance或放松exact-four assert；pairwise F redesign暂缓。下一步只做机械preflight：fresh transient readout episode保留exact hereditary graph与已有lifetime `node_learned_bias_delta`/`edge_learned_forward_gate_delta`，不携带训练期ThoughtEvent/working-set provenance，并保持ordinary provenance在新episode正常启用。

active：`REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_POST_H128_REFERENCE_CAPACITY_CONTENTION_SOURCE_FIRST`

next：`PREFLIGHT_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_FRESH_TRANSIENT_LEARNED_DELTA_READOUT`

不得启动fresh formal replacement；先审计existing owner/reset/clone API并验证paired intact/cut机械合同。transfer/G/fitness/Selection继续HOLD。
