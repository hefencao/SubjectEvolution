# Natural horizontal token-content effect panel — frozen assessment

状态：**FORMAL ASSESSMENT / FROZEN RESULT**

本结果只拥有 fresh76900 自然水平 epistemic packet 的 **presence-preserving token-content-only immediate effect** 结论。它不拥有语义正确性、长期 memory、utility、fitness、Selection 或 V7 结论。

## 1. 冻结身份

- target canonical SHA-256：`bfcaae08cd6d951124c9e0febd2e9963aa67ab0a2b2fbfe945ea82f5b4f7c8a4`
- raw canonical SHA-256：`a1834042f38cd3e60b35442522c8351cd6f068a6f779e1a5c97eb5fe2b18e8d6`
- raw file SHA-256：`e0d14faeab923839d78100cc75a4d2d0d49eaf479055a35a74a4f9d5e6b038e9`
- raw closeout canonical SHA-256：`5af9dd24fa399fdd96065f52d9dd695502f87915b2783add21bcf6782953eca6`
- seed manifest SHA-256：`84b0568e96f6fd5c54f118be59cc69ae7cf1deb3a1eadc3dbc8edb4db7d836e5`
- assessment canonical SHA-256：`2496def9c12a319d84b6501e0b547efb6e6bc4d4fbd5972371dfb988597eabca`
- assessment file SHA-256：`62a2292976939bbbd8bb2e1fa1159bcc31af4209f2696bb42cff148d9b77be3b`
- assessor source SHA-256：`3e4ea3dfeed8e39898c21e9f7de3ce0b5bc043fe65112032b11fd0ca700f2cb8`
- fresh family：`76900101..76900132`
- independent unit：完整 exact192 F1 world-seed trajectory
- source count：32
- formal raw invocation：1；fresh rerun：0

## 2. 预注册分类顺序与正式结果

v0.767 在看到 fresh76900 outcome 之前已经冻结解释顺序：

1. `seed_source_support >= 8/32` 才允许继续；
2. `seed_evaluable_support >= 8/32` 才允许解释 effect breadth；
3. 两门均通过后，以全部 32 个独立 seed 为分母：`0 => ZERO`，`1..7 => SPARSE`，`>=8 => BROAD`。

fresh76900 的正式结果为：

- token-source support：**24/32**，source gate PASS；Wilson 95% CI `[0.5789344, 0.8674760]`；
- immediate-followup evaluable support：**24/32**，followup gate PASS；Wilson 95% CI 同上；
- seed-level token-content primary effect support：**0/32**；
- 因此前两门均通过，正式 breadth classification 是 **ZERO**；0/32 Wilson 95% upper bound 为 **0.1071792**。

事件共有45个，45/45均在 fixed horizon 内可评估，0 right-censored，0 primary-positive。事件 multiplicity 是同 seed 内相关支持信息，不是额外独立 n；`0/45` 的 event-level interval 只能作诊断，不能替代 `0/32` seed-level formal estimand。

## 3. ZERO 的关键上游定位：natural addressed content dose 为零

对 45 个已按预注册 source contract 纳入的 natural token-address events：

- `content_active = false`：**45/45**；
- direct token input contribution 非零：**0/45**；
- token-content-only same-world non-direct delta > 0：**0/45**；
- token-content-only immediate-next-world primary delta > 0：**0/45**；
- token-content-only source/followup Action-potential delta > 0：**0/45**。

与此同时，这 45 个 event 并非没有 token-address结构：每个 event 都至少有一个 direct token-address node（总47个 direct nodes），并且每个 event 都保存2次 same-boundary internal cognition capture；LIVE replay、actual sequence 与 followup boundary integrity 全部 exact。

因此，正式 `ZERO` **不能解释成“自然非零 token content 已经进入图，但图无法传播它”**。在本 panel 中，已被 address 的 token-coordinate input value 本身始终为零，所以 ZERO 主要被上游 `addressed token-content activation/opportunity = 0` 所支配。`content_active` 在预注册里只是 diagnostic，而不是资格门；因此该定位不能事后取消或改写 ZERO，只能限制 ZERO 的机制解释范围。

## 4. Presence/all-ingress support 证明“整个 packet ingress 都失效”也不成立

同一个 LIVE capture 上，support-only 的 all-ingress cut 同时去掉 port86 presence 与 ports87..110 token content。虽然 token content 在45个event上均为零，all-ingress cut 仍观察到：

- source-world non-direct effect：**5/32 seeds**（5/45 events）；
- immediate-next-world non-direct effect：**4/32 seeds**（4/45 events）。

对应 seed 为：

- source：`76900106, 76900119, 76900123, 76900126, 76900129`；
- next-world：`76900106, 76900119, 76900123, 76900129`。

由于 token content 在这些 event 上也为零，这组 support 主要说明 **packet presence / all-ingress route 在自然 F1 中确实可以穿透到 non-direct graph state**。所以当前断点不能粗略归类为“packet delivery/Subject Graph ingress 全部无效”；更窄的问题是 content value 在 sender→packet→receiver→addressed-coordinate 链上的哪一层变成或保持为零。

## 5. Provenance 与 apparatus 边界

raw closeout 已确认32/32 final、6144/6144 world steps、0 partial、0 nonempty stderr、16 workers、无 rerun/resume/seed replacement/horizon/rate rescue。fresh76900 永久 consumed。

formal event 的冗余 `event_sha256` 在 v0.768 `normalize_event()` 追加派生 `right_censored` 字段之前计算，因此它只证明 pre-normalization payload。45/45 historical event SHA 均可精确复原；normalized event 完整性由 seed aggregate `record_sha256` 与 top-level raw canonical SHA 继续覆盖。external raw 从未因 closeout 或 assessment 被改写。

## 6. 允许与不允许的科学结论

本结果允许：

- natural token-address source breadth 在该面板中足够；
- immediate followup opportunity 足够；
- 按预注册 all32 seed-level estimand，natural token-content effect breadth 正式为 **ZERO**；
- ZERO 同时被 `content_active=0/45` 强烈上游定位，非零 content 的 transfer sensitivity 尚未被自然数据识别；
- packet presence/all-ingress 在少数独立 seeds 上有 non-direct causal support。

本结果不允许：

- 声称自然非零 token content 已证明“不能传播”；
- 用 `0/45` 当45个独立重复；
- 通过增加 seed、延长 horizon、强制非零 token、预植地址或修改 mutation/packet rate 来救这个 negative；
- 声称 semantic correctness、long-term readback、utility、fitness、Selection 或 V7；
- 据此新增第二 knowledge cognition network、semantic adapter、teacher 或 designer value。

下一层若继续，应先 source-first 区分自然 token-content activation 链中的 sender payload、physical/knowledge-copy payload preservation、receiver ingress content，以及 payload coordinate 与 heritable receiver address 的实际 overlap；只有在证明自然非零 content dose 存在之后，才有资格重新讨论 content-sensitive graph response。
