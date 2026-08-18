# PRED-LRQ0 Shared latent-token Recall owner / source audit

状态：**OWNER/SOURCE AUDIT COMPLETE / PREREGISTRATION SOURCE READY**。

## 1. 观察

PRED-CTX0 已证明 current fact 可在同一 live activation 前寻址 strict-prior ThoughtEvent；PRED-RBW0 已证明一个已选 ThoughtEvent 可在同一 activation 中读取多个 token coordinates。两者仍未回答：predictor / solver / future branch 能否用自身 latent state 的部分维度请求同一个 ThoughtEvent owner，而不是依赖 current-fact address 或各自维护 memory。

源码审查发现：

1. `bounded-delayed-token-similarity-candidate-v1` 已有 value-neutral token cosine、control-coordinate exclusion 与 deterministic tie-break；
2. 该能力当前属于 post-activation trace association，并以 token 内 request port 触发，不应把其 request-bit 协议强塞进 live Shared Recall；
3. ThoughtEvent arena 已拥有 strict-prior event/token identity、retention 与 PRED-RBW0 multi-coordinate ingress；
4. 因此缺口是**query route/ABI**，不是 memory owner、Goal owner、planner 或新的 similarity network。

## 2. Existing-owner composition

接受的最小组合：

```text
branch-produced latent state
-> Shared Recall Request
   - requested mask
   - partial/full query token
   - coordinate mask
   - request_source provenance
-> existing value-neutral token cosine primitive
-> existing strict-prior ThoughtEvent arena
-> one selected historical token
-> existing PRED-RBW0 multi-coordinate recall ingress
-> one ordinary live graph activation
```

`request_source` 只允许用于 provenance/audit，不参与 similarity、threshold、tie-break、read strength 或 value。相同 arena + 相同 query/mask 在 `neutral-predictor`、`general-solver` 或 future branch source 下必须选中相同 event。

## 3. Query geometry boundary

partial query 通过 coordinate mask 表示“哪些 latent dimensions 参与寻址”，但不允许把这些维度命名为固定 goal/desire/failure semantic ports。被 mask 的坐标必须同时从 query 与 historical candidate similarity 中排除，因此控制/无关维度不能通过自匹配抬高 score。

Shared Recall owner 持有统一 similarity threshold；branch 不能每次请求时自定义阈值来改变 memory-selection semantics。

## 4. Legacy boundary

- `single-latest-prior-thought-event-recall-v1` 不接受 branch latent-token request；
- `single-fact-addressed-prior-thought-event-recall-v1` 不接受 branch latent-token request；
- `bounded-multi-coordinate-fact-addressed-prior-thought-event-recall-v1` 继续作为 current-fact R0 fast path；
- 新 latent-token query route opt-in/default-off；
- 不改变 PRED-CTX0/RBW0 frozen claims。

## 5. Not admitted in this audit

本次不准入：

- predictor 自动生成 query 的学习机制；
- prediction-failure recursive recall；
- historical prediction evidence sidecar；
- cognitive microsteps / solver scheduler；
- candidate target/argument widening；
- relation/value/Q/planner/rollout；
- multi-history merge；
- `TOPO-T0`。

## 6. New-mechanism gate

- `mechanism_kind`: `route`
- `unexplained_observation_evidence_ids`: `EVID-PRED-LRQ0-OWNER-AUDIT`
- `existing_mechanisms_inadequate_reason`: PRED-CTX0/RBW0 own current-fact addressing and selected-token read bandwidth, while Stage-3B-2 owns token-similarity mathematics only in post-activation association. No existing live route accepts a branch-produced partial latent-token query before the same activation through the shared ThoughtEvent owner.


## 7. Diagnostic closure before preregistration

Diagnostic-only `70701..70704` 在固定 query/read geometry 上均支持：`neutral-predictor` 与 `general-solver` 只改变 provenance 而 event/tick/similarity/read state exact；masked-out query coordinates 的大幅改写不改变 selection；request-cut 产生 zero selection / zero active ingress；selected token 的 disjoint read coordinates `(0,2,4,6)` 仍在同一次 live activation 中进入 downstream graph。

该 diagnostic 只证明 assay 可识别，不是 formal evidence。正式 source freeze 后仅允许 fresh `70801..70804`。
