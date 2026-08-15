# SG-42 stochastic-approximation exponent development

状态：**DEVELOPMENT-NEGATIVE-STOP-STOCHASTIC-EXPONENT-SEARCH**。本页不资格 production capability，也不改变 SG-38 原始物理归因 formal verdict。

## 冻结身份

- development seeds：`42001, 42002`
- training episodes：`192`
- physical worlds：`exposure-causal / defense-causal`
- custody recodings：`rest-contained / signal-contained`
- schemes：fixed `n^0`、`n^-1/2`、理论内部点 `n^-3/4`、endpoint `n^-1`
- 32/32 records 完整；上传 development report 已由 frozen authority assembler 独立重组并 byte-exact。

## 结果

| scheme | mean |noncausal edge| | mean |noncausal physical gain| | mean causal edge | mean causal physical gain | causal edge floor | all 4 core |
|---|---:|---:|---:|---:|---:|---:|
| fixed | 0.1220 | 0.1927 | 0.5706 | 0.5104 | 8/8 | 6/8 |
| `n^-1/2` | 0.0480 | 0.0938 | 0.3013 | 0.4427 | 8/8 | 7/8 |
| `n^-3/4` | 0.0420 | 0.0833 | 0.2029 | 0.3542 | **0/8** | **0/8** |
| `n^-1` | 0.0518 | 0.1146 | 0.1410 | 0.2344 | **0/8** | **0/8** |

`n^-3/4` 的确比 `n^-1/2` 进一步降低 noncausal edge / physical spillover，但代价是 causal edge 8/8 全部跌破 SG-38 冻结的 `0.25` floor；`1/n` 同样过度衰减。`pre_delayed_write_exact` 在所有 scheme 都为8/8，因此不是 shortcut / value-carrier污染。

## 合法结论

SG-41/42 共同表明：**仅把所有 delayed-credit update 随全局 feedback count 一起变小，可以降噪，但不可同时保持当前主实验要求的 causal retained signal。** 因此按 preregistration，stochastic exponent 搜索到此停止；禁止继续扫描 `0.6/0.7/0.8` 或根据失败组合回调 SG-38 threshold。

下一 component 必须改变“零均值 credit 如何被长期积分”的结构，而不是继续全局缩步长。优先检验 local predictive-residual / symmetric stabilization：只使用现有 eligibility、graph-owned modulation 与本地 learned delta，不读取 causal stage / Action / loss identity / ThoughtEvent identity。
