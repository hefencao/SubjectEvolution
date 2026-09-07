# Natural horizontal token payload-address overlap panel — frozen assessment

状态：**FORMAL ASSESSMENT / FROZEN RESULT**

本结果只拥有 fresh77000 自然水平 epistemic packet 在 **same-packet token payload × receiver token-address coordinate joint dose** 上的结论。它不拥有语义正确性、utility、fitness、Selection、V7，也不直接拥有“为什么局部 support 总是不相交”的机制结论。

## 1. 冻结身份

- preregistration canonical：`9b6e406b0aca1feb6fa53464096b41150edcc766a346079ae6871804e9dd97ed`
- target-freeze review canonical：`9057b35fa86f6d346b0ffdd6ede07d62691b55265e134e06567e05cc5fc8f6f1`
- target canonical：`9a863d0158e71c6ba1efe050c8b2d0ad1e292e4e4b156596ac69e11ab000f7f4`
- raw canonical：`c78e454771176180ddd91fd7d22b1571d3851ddb2e149ba2f7f611daa64f3fbc`
- raw file SHA：`e168a99325e3a83b3006649745aab09750e01a2e25a3e17849885d8cadd0dd3a`
- raw-closeout canonical：`34bfb501fd2fe96cd431707f4436b8c4ed6f216a3d0447d74efd21785227e2c6`
- 32-seed manifest SHA：`5ef6355105b5d500b004f7b6c6a448249b08fadcbdbe3e91b0c5d17087bee391`
- assessment canonical：`3991adfc1b51fb96134b70b3619d59732db2c24852a123f85539695d0f9ceddd`
- assessment file SHA：`ff37410bd1a620a31eb52dcc679a2feca0cd511cfd234532d8b6a33e62f53ca6`
- assessor source SHA：`5af2dbdae8757d16a2ac0b48c00b19ebc597ae6ca3762cbd583c089b59d390ec`
- fresh family：`77000101..77000132`
- independent unit：完整 exact192 F1 world-seed trajectory
- source count：32
- fresh formal raw invocation：1；rerun/resume：0

## 2. 预注册解释顺序

v0.776 在 fresh77000 identity 选择之前已经冻结：

1. 先看 S0 `token_address_source_seed_count`；只有 `S0 >= 8/32` 才允许解释 primary；
2. primary 是所有32个独立 world-seeds 上的 S3 `quantized_payload_address_overlap_seed_count`；
3. S3 breadth：`ZERO=0/32`、`SPARSE=1..7/32`、`BROAD>=8/32`；
4. S1/S2、quantized-nonzero 与 quantization-erasure 用于 stage localization，不改变 primary denominator；
5. 每个 seed 同时进入一个 exclusive deepest-stage category；quantization-erasure另保留为非互斥诊断。

这个顺序避免看到 0 overlap 后再缩 denominator、筛 content-positive event 或重写 gate。

## 3. Formal primary：S0 过门，S3 = ZERO

fresh77000：

- S0 token-address source：**23/32**，source gate PASS；Wilson95 `[0.5463, 0.8444]`；
- S3 quantized-payload/address overlap：**0/32**；
- 因 source gate 已通过，S3 primary 可正式解释为 **ZERO**；
- 0/32 Wilson95 upper：**0.1071792**。

因此本 panel 的正式结论不是“source 太少所以不可解释”，而是：

> 在固定 fresh32×exact192 F1 轨迹上，natural same-packet quantized token payload 与 receiver token-address 的 seed-level joint-overlap breadth 为 **ZERO**。

这仍是 joint-dose / exposure 结论，不是 graph response、semantic value 或 utility 结论。

## 4. Deepest-stage partition：断点发生在 quantization 之前

32个 seed 的互斥 deepest-stage partition：

| category | seeds |
| --- | ---: |
| `NO_TOKEN_ADDRESS_SOURCE` | **9** |
| `TOKEN_ADDRESS_SOURCE_SENDER_FLOAT_ZERO` | **4** |
| `SENDER_FLOAT_NONZERO_ADDRESS_DISJOINT` | **19** |
| `SENDER_ADDRESS_OVERLAP_ALL_ERASED_BEFORE_QUANTIZED_OVERLAP` | **0** |
| `QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT` | **0** |

对应非互斥 stage support：

- S0 token-address source：23/32；
- S1 sender-float nonzero：19/32；
- S2 sender-float × receiver-address overlap：**0/32**；
- parallel quantized-payload nonzero：18/32；
- S3 quantized-payload × receiver-address overlap：**0/32**；
- quantization-erased-at-address：**0/32**。

因此首个硬断点已经出现在 **float sender support 与 receiver address support 的 same-packet intersection**：S2 在 quantization 之前就是0。

所以本结果不支持“量化把本来有用的 addressed content 全抹掉”作为当前 primary ZERO 的解释。量化确实在历史 development 中能稀疏化 token，但 fresh77000 这里没有任何 S2 opportunity 可以被量化继续破坏。

## 5. Event-level geometry：不是两个全局 coordinate vocab 完全分裂

45个 token-address source events 只作 intensity/geometry support，不是45个独立样本：

- sender-float nonzero：**31/45 events**；
- quantized-payload nonzero：**26/45**；
- sender-float/address same-packet overlap：**0/45**；
- quantized/address same-packet overlap：**0/45**；
- quantization-erased-at-address：**0/45**。

但跨整个 frozen cohort 看 coordinate support：

- sender-float coordinate union：**23/24**；
- quantized-payload union：**19/24**；
- receiver token-address union：**21/24**；
- sender/address global-union intersection：**20/24 coordinates**；
- quantized/address global-union intersection：**16/24 coordinates**。

因此不能把 `0/45 same-packet overlap` 解释成：

> sender 与 receiver 使用了两个彼此不相交的全局 token coordinate vocabulary。

全局 coordinate 可兼容性很广；失败发生在 **同一物理 packet、同一 receiver activation 的局部 support co-alignment**。

## 6. 这次 ZERO 比 v0.771 更精确地关闭了什么

v0.771 的 token-content effect ZERO 被 `addressed content_active=0/45` 支配；当时缺失 same-packet full24 joint masks，所以不能知道是 sender 本身为零，还是 sender content 与 receiver address 没对上。

fresh77000 现在把这一歧义拆开：

- token-address source不是问题：23/32；
- sender content不是整体缺失：19/32；
- quantized content也不是整体缺失：18/32；
- 真正首先降到0的是 S2 **sender-float/address same-packet overlap**。

因此 v0.771 的“addressed token-content activation zero”现在被进一步定位为：

`natural sender content exists + natural receiver token address exists + local same-packet coordinate support does not meet`

这解释了为什么后面的 content-sensitive graph response根本拿不到自然 joint dose，但仍未说明这种 local disjointness 为什么形成。

## 7. 仍然开放的三类解释

本 panel 没有资格从 observation 直接选择以下哪一个：

1. **稀疏随机几何 / chance**：每个 event 的 sender/address masks 都极窄，45个event仍可能因稀疏组合得到0；
2. **结构性 anticorrelation**：sender content coordinate 与 receiver address coordinate 的生成、遗传、时序或实体条件可能系统性错开；
3. **缺少 co-evolution / credit coupling**：两边都能独立演化出丰富 coordinate support，但没有机制让跨实体 sender content 与 receiver address 获得共同生态反馈，从而长期保持“各自存在、局部不相遇”。

还必须检查 production owner/code path，不能仅凭 aggregate geometry 猜测第3项。

## 8. 不允许的结论与 shortcut

本结果不允许：

- 因 ZERO 直接调 quantization scale/clip；
- 提高 token-address mutation/presence rate；
- 提高 packet/mutation rate；
- 强制 sender nonzero；
- 预植匹配 receiver address；
- 延长 horizon、追加 seed 或重跑 fresh77000；
- 将全局 union overlap 当作 same-packet因果证据；
- 将45个event当45个独立 n；
- 声称 natural nonzero joint dose 已进入 graph 但 graph 不响应；
- 声称 utility、semantic correctness、fitness、Selection 或 V7。

## 9. 下一 P0

`REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_LOCAL_SUPPORT_DISJOINT_ATTRIBUTION_SOURCE_FIRST`

下一单元必须保持 Zero-Simulation/read-only，优先审查 production sender-coordinate、receiver-address-coordinate 的生成/遗传/credit ownership，再评估 frozen raw 上的稀疏几何信息价值。只有定位 local disjointness owner 后，才讨论是否需要新 observer、measurement 或一般性架构调整。

## 10. v0.782 external-validity authority overlay

后续 authority non-regression review发现，本 result 的 frozen runner直接调用 F1 `_run_arm()`，而该路径使用 fixed8 carrier、0.75×3 standing bootstrap、NGLK ON、frozen node/edge expression morphology 和 inherited-strategy neutralization。这些都已由长期 U0/A1 authority 明确归类为 **A1 assisted search/source-health substrate**。

因此本文件前述 raw identity、S0=23/32、S3=0/32、`ZERO` classification、deepest-stage与post-hoc geometry全部保持不变；但 external-validity scope收紧为：

> **conditional on the frozen A1-assisted F1 substrate**。

它不再拥有“U0 unassisted natural Subject Graph 的 joint payload/address breadth为ZERO”的 authority。v0.780 的 sparse-geometry/anti-correlation诊断仍可在A1条件下使用，但 NGLK 不得作为反驳 U0 hereditary/search-geometry gap 的正面证据。一般 natural Knowledge 下一步必须先恢复 empty-founder + generic topology/trace + NGLK-OFF + no-standing-bootstrap/no-strategy-surgery 的 U0 composition。

Authority review：`docs/迭代/v0.782_natural_horizontal_knowledge_unassisted_baseline_authority_recovery_source-first审查.md`。
