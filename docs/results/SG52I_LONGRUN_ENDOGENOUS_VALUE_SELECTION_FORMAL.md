# SG-52I long-run endogenous graph-owned value selection — formal recovery

## 1. Frozen result identity

- stage：`SG-52I`
- frozen target SHA-256：`fcc650487055e3b1631f2251158a63a3eef343c4dc04fffe27785fdc699ebc1a`
- user-local final bundle SHA-256：`e5be72480c661339fddea6fc236fdc1de03c8828d85fa5ac9ae8b52f66058ad3`
- canonical reassembled `formal_report.json` SHA-256：`a5fdde616a9a555f3293076955005db2128cae4494d03eab61356e961ed53cc6`
- canonical reassembled `formal_assessment.json` SHA-256：`36cb582cde344ef762b800d4a89268e6eb73e36a80efe10d880804db0e52d6f1`
- 8 fresh source × 2 Action recoding = 16/16 records complete；frozen assembler 独立重组与上传 report/assessment byte-exact。

原 frozen assessor 输出 `NOT-QUALIFIED-LONGRUN-ENDOGENOUS-GRAPH-OWNED-VALUE-SELECTION`，`2/8` source。但该数值**不能作为有效 formal scientific verdict**，原因见下。

## 2. Frozen assessor 的 Action-recoding observer bug

SG-52I 的 source-level context gate 复用了 `_attached_action_contrast()`。该 helper 在计算“contained share”时固定使用：

```text
REST / (REST + SIGNAL)
```

然而 frozen route 同时包含：

- `rest-contained`：`REST -> ATTACHED_CONTAINED`；
- `signal-contained`：`SIGNAL -> ATTACHED_CONTAINED`。

因此 `signal-contained` arm 的 observer 把 **exposed Action 当成 contained Action**。这个错误只发生在 observer/assessment；subject path、policy mapping、ordinary custody physics、mutation、birth/death、fitness、hidden schedule 与 lifecycle selection 本身没有读取该 observer。

所以：

- frozen target / records / original negative assessment 全部保留；
- 不修改 frozen SG-52I source/target 来“重写 formal”；
- 原 `2/8` formal verdict 标记为 **invalid assessor result**，而不是 scientific negative；
- 新增 posthoc diagnosis 只能做机械语义纠错，**不是 replacement formal**。

## 3. Recoding-aware posthoc diagnosis

只把 contained Action 按 frozen action map 正确解释，其他 gate / source / raw record 完全不变后：

- hard mechanism healthy：`16/16`；
- 四项 primary lifecycle direction 同时 `intact > write-cut`：`15/16`；
- 唯一 lifecycle-negative record：`1644652191 / signal-contained`
  - final alive：`-23`
  - living lineages：`-1`
  - cumulative births：`-187`
  - final-alive pair wins：`-1`；
- corrected source-mean hidden-context adaptation positive：`2/8`；
- 同时满足 corrected context gate + 两 recoding primary lifecycle direction 的 source：**`1/8`**。

因此 observer bug **不会把 SG-52I 翻成 positive**。修正后的证据反而更明确：长期 retained learning / value mutation 带来的 lifecycle advantage 很常见，但 hidden high/low regime 的行为切换并没有稳定复现。

posthoc canonical diagnosis：`studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1/formal/posthoc_recoding_diagnosis.json`。

## 4. SG-52H development 的同一 erratum

SG-52H 也复用了同一 legacy observer。其 lifecycle 4/4 positive 不受影响；但 `signal-contained` 的 context 数值必须翻转语义：

| seed | rest-contained corrected | signal-contained corrected | source mean corrected |
|---|---:|---:|---:|
| 52721 | +0.075303 | -0.082796 | -0.003746 |
| 52722 | +0.042732 | +0.026702 | +0.034717 |

所以 SG-52H 的 context source-mean 实际为 `1/2` positive，而不是原报告的 `2/2`。SG-52H 仍保留 4/4 mechanism healthy、4/4 primary lifecycle positive 的 development component evidence，但它**没有有效资格化 hidden-context adaptation readiness**。

## 5. 与原始 ThoughtEvent 主实验直接相关的 value observer

SG-38/44 原物理抢夺链自设计之初固定把 delayed actual settled material loss 放在：

`resolution_resource_delta.0`

这不是根据 SG-52I outcome 选择的新 coordinate。对 SG-52I 16 个 final intact population 做全量 observer 后，该既定 coordinate 的 population mean hereditary `node_modulation_gate`：

- positive：`14/16`
- exact zero：`2/16`
- negative：`0/16`

这说明 ordinary lifecycle selection 反复富集出与原物理 loss coordinate 同 owner 的正向 hereditary readout，但它**仍然只是 component evidence**：population mean 不是一个可回写主体的 genotype，也不能据此挑 winner/sign 或宣称 hidden-context value selection formal qualified。

## 6. Scientific consequence

SG-52I 关闭了一个重要诊断边界：

1. candidate/value owner、ordinary mutation supply、retained plasticity 与 lifecycle leverage 均不是缺失；
2. long-run lifecycle direction 在 fresh formal panel 中高度复现（15/16），但 hidden-regime switching 不稳定；
3. 因此继续在 SG-52 hidden proxy 上通过调 contest/dwell/horizon/learning rate 去救 context gate，会再次把代理 component 变成主线；
4. `docs/迭代/v0.193_思维链分层归因主实验链路.md` 已明确：value-selection component 的合法用途是证明 owner / 定位缺口，不能替代原始物理 ThoughtEvent 主实验。

下一动作改为**直接 evolved-value physical integration development**：用全新 source 在冻结 SG-52 long-run selection owner 中从 zero founder 演化，然后不按 outcome/value sign 挑 winner，只按 final living lineage identity 取 hereditary representative，清空 lifetime acquired state，把与 SG-38 固定 physical loss coordinate 同身份的 hereditary gate 接回 SG-44 原 robbery early/late causal chain。若直接整合失败，再按主实验固定分流定位 value carrier / attribution / physical manifestation，而不是先救 hidden proxy。
