# SubjectEvolution 当前项目状态
版本：**0.287.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`PREFLIGHT_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK` 已完成：v0.638 **19/19 source facts + 27/27 mechanical contracts + 8/8 focused PASS**，Simulation/fresh science/shared runtime均为0。v0.637的dedicated24D query/readback设计没有发现机械矛盾；下一步是shared implementation admission review。

## 2. 当前 shared capability 边界
- packet substrate、86D fact base、0.287.0 heritable epistemic addressability均shared FULL-accepted；immediate received evidence已ROBUST因果资格。
- persistent `KnowledgeArena` + `ThoughtTokenPayloadStore` 真实存在，但production仍没有later readback。
- v0.635阻断24D operation-token aliasing；v0.636选择same-graph dedicated query；v0.637冻结24D packet-basis quantized query + independent scalar request、content-level ranking与staged cost。
- v0.638确认真实current storage为v14；未来三个whole-node fields必须显式升v15。真实v14 snapshot在shadow migration中恢复为`-1/0/0`；当前loader会拒绝v15，避免静默schema漂移。
- single-parent、two-parent recombination与GenomeOrganization可在字段进入`node_structural_array_names()`后复用existing whole-node locus machinery；constructor/clear/node-disable/snapshot migration/birth mutation/accounting仍需显式实现。
- default-off新mutation route要求0新增RNG draw；preflight shadow已验证。
- staged debit已闭合：projection不足0 debit/0 reservoir exposure；search不足只保留projection debit且0 payload read；read不足保留projection+scan、允许ranking但0 decode/0 neural exposure；成功机械例为`6+3+29=38 units`。
- duplicate copies仍按copy付scan，但ranking按receiver-local `local_content_id` collapse；same-chain exclusion不减少scan；distinct equal-best继续fail closed。
- current base input=86D，existing epistemic suffix=25D，future total=111D；selected row只改25D，first86D与所有unselected111D exact。
- current ordered cognition max2只允许world→internal1与internal1→internal2两次readback transition；terminal无consumer时0 projection/search/read debit。
- shared implementation尚未准入；Knowledge-ON ecology、Selection/V7继续HOLD。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.638 mechanical preflight完成；下一P0为shared implementation admission review。
- `[EVOLVE-SUBJECT]`：若下一review准入，后续implementation将是semantic/shared runtime change，需要版本推进与bounded FULL。
- `[BRANCH-EXP]` / `[PARAM-EXP]` / `[EVOLVE-ENV]`：当前无active unit。
- `[ENGINEERING]`：current SubjectVM storage仍v14、runtime仍v29；本轮未修改shared code。
- `[DOC-GOV]`：current authority为v0.638 preflight；machine tree下一节点为implementation admission review。

## 4. 当前验收状态
architecture与mechanical feasibility已经收敛，但production capability仍不存在。当前不允许把“preflight PASS”写成“later memory已经可用”；也没有证据说明自然演化会形成有效query或readback会提高fitness。

## 5. 下一动作
唯一P0：`REVIEW_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK_SHARED_IMPLEMENTATION_ADMISSION`。只做zero-Simulation admission review：冻结最小shared patch、storage v15/旧checkpoint兼容、config/accounting/lifecycle、host selector与max2 insertion、default-off identity和最终FULL边界；通过后才启动独立 `[EVOLVE-SUBJECT]` implementation unit。
