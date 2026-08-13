# SG-12A — fact-causal modulation readout architecture control

本 study 只比较 feedback plasticity 的 modulation readout owner，不同时改变 policy exposure、temporal eligibility、learning rate 或历史 selector。

新增 opt-in `non-action-feedback-causal-subgraph-mean-v1`；旧 `mean-expressed-v1` 保持默认并保持旧 canonical config identity。新 readout 只把**当前 tick 实际非零的基础 Objective-Fact feedback path**作为 causal root，并沿 zero-delay、nonzero-gate Subject Graph path扩展 readout mask。own-Action one-hot 可以作为普通 graph context，但不能单独建立 modulation root；interaction-event 扩展 carrier 当前也不自动取得该权限。

Objective-Fact 仍然不是 reward/value。资格门除了 zero-fact isolation 与 ±fact signed learning，还要求保持同一 positive Objective-Fact 时，仅反转普通 graph feedback gate 就能反转 modulation sign，以证明 sign authority 位于 graph interpretation 而不是 Objective-Fact carrier。

五臂保持相同 graph capacity、Action readers、prior sampled-policy eligibility 与 initial policy draw：legacy+zero fact、fact-causal+zero、fact-causal+positive、fact-causal+negative、fact-causal+positive但反转 graph fact gate。该 shared config/runtime 候选必须经过 bounded FULL 才能晋升。
