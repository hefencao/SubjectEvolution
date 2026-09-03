# Subject heredity：joint reproduction descendant ancestry / fitness v3 frozen result

状态：**COMPLETE / SINGLE-USE 412XXX / EFFECTIVE EXPOSURE 26/32 / POSITIVE JOINT-PARENT DESCENDANT-ANCESTRY EFFECT NOT QUALIFIED / Selection + V7 HOLD**

本文件是 v0.498 endpoint-scope repaired v3 panel 的唯一冻结数值叙事 owner。科学 estimand / support gate / budget 保持 v0.491 source-first blueprint；mechanical apparatus 保持 v0.494 built-in-resolver checkpoint/replay owner + v0.497 endpoint-publication-scope owner。这里不修改 frozen target、seed、window、ecology、joint transaction semantics或effect gate。

## 1. Execution integrity

v3 preregistration commit=`180407471c2365d253afa797068817740a93f739`。正式执行只调用一次 `run-panel --max-workers 16`：

- frozen source：`412101..412132`，32/32；
- target canonical=`8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a`；
- target file SHA=`b44d3df8a2d45342cd6af154a696d423b1e7c746f3189451f45c8e96fd06ba59`；
- final artifacts：32/32；partial=0；child stderr nonempty=0；outer rc=0；
- `execution.json` file SHA=`a6da699549abb91423ac9b5429a5c2ce84efa1ab3aebd737f50325314479eb98`；
- observed world steps=`68157`，低于 frozen maximum `98368`；
- automatic rerun/resume/replacement/window extension/run-until-k：全部 false；
- independent assessor只在32/32 final + 0 partial后运行一次。

Assessment canonical=`2c471902cb927267cf3202f581ab2bac7ce7828993f28f7e53016253623da0c0`，file SHA=`c47d55cbe3da69607f44b6904dca44d0a283dd8e83a83dede842adebba0b21fc`；artifact manifest canonical=`56bf5de17f98c817d97d251652e5474a382052b3d6e74c6ccab263558a274457`，file SHA=`3a1157bb64df6dd1e658d4b10d20c36070fb748ce8666d1df0282689120bf51e`。tracked result summary canonical=`1aa9c10922a75f71d0d7dd647fbbd4c9c92b12a56ca4fb4dfd50f0b4b476fa54`，file SHA=`c409e52d18c24a408f00ada3fbb2f0d47ded588456a0e80147649aace9cbf3ae`。

Historical `409101` mechanical preflight属于 apparatus evidence only，不参与本次 effect inference。

## 2. Effective joint exposure support is no longer the bottleneck

32 sources中 **26** 个在 fixed 1024-step common independent prehistory 内出现 first effective joint event；support floor仅为8，因此方向判断合法。

first effective ticks：min/median/max=`47 / 277 / 994`。6/32 source在fixed window内无effective exposure，按预注册保留为non-exposed，不替换、不延长。

这关闭了“joint treatment几乎从不表达，所以无法评价”的解释；但26/32不是新的production adequacy threshold。

## 3. Primary effect fails the preregistered positive direction gate

Primary=`joint - independent final living descendant genetic ancestry mass / landmark acting parent`。

26 exposed sources：

- positive：**7**；
- negative：**9**；
- exact zero：**10**；
- median=`0.0`；min=`-1.5`；max=`1.25`。

预注册 positive gate要求：

- positive sources `>= ceil(0.75×26)=20`；实际 **7/26**；
- median `>0`；实际 **0.0**；
- effect-size floor：none。

因此独立 assessor 的正式分类为：

**`COMMON_EXPOSURE_SUPPORTED_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED`**

这不是“support不足”：support已经26。也不能反向宣称joint transaction一般有害，因为预注册没有negative-effect qualification gate，且positive/negative/zero三类都大量存在。

## 4. Divergence develops over the follow-up, but never becomes directionally stable

living descendant ancestry delta：

- +256：4 positive / 7 negative / 15 zero，median=0；
- +512：6 positive / 9 negative / 11 zero，median=0；
- +1024：7 positive / 9 negative / 10 zero，median=0。

因此不是“landmark后完全没有causal divergence”；分歧会随ordinary lifecycle传播，但正负两向同时出现，直到1024步仍没有稳定正向占优。

Secondary cumulative ancestry-weighted descendant birth-mass delta同样混合：7 positive / 10 negative / 9 zero，median=0，min=-1.0，max=1.25。

## 5. Joint transaction is mechanically/scientifically expressed, but expression does not equal ancestry advantage

在26个exposed landmark：

- independent landmark physical births总数=`36`；joint=`28`；
- independent successful REPRODUCE participants总数=`36`；joint=`54`；
- joint相对independent的two-parent birth count delta总和=`+70`，**26/26 exposed sources均为正**。

all-source secondary ITT：

- cumulative births / initial：mean=`-0.00260417`，median=0；
- final alive：mean=0，median=0；
- successful REPRODUCE participant count：mean=`+2.125`，median=`+2`；
- ordinary deaths：mean=`-0.0625`，median=0。

在exposed subset里 successful participant delta均值=`+2.6154`，23/26为正。

所以joint transaction确实改变了event/participant/ancestry路径；“treatment根本没表达”不能解释primary failure。但one-slot joint event压缩physical birth event数量、增加acting-parent success/双亲ancestry credit后，净 descendant living mass仍可能被后续survival/reproduction/slot competition抵消或反转。

## 6. What this result closes and what remains open

本结果排除两个过强解释：

1. **effective joint opportunity supply太低，无法评价**：不成立；26/32 exposed，远高于support floor=8。
2. **joint transaction只改变 bookkeeping，不进入ordinary trajectory**：不成立；landmark participant/birth结构与后续two-parent birth均系统性变化，且+256/+512/+1024 ancestry delta出现真实正负分歧。

仍未识别的是：

- event-level one-slot/two-parent credit、physical child count、cost/fertility与carrier placement各自如何贡献；
- 为什么一些source获得正 ancestry delta、一些为负、一些归零；
- 后续 survival、ordinary reproduction、capacity competition与descendant credit dilution中哪一层主导符号翻转。

因此不能 result-first 调half-cost、child count、capacity priority、horizon、population cap或Selection gate。

## 7. Explicit non-authorizations

本结果不授权：

- seed replacement、window extension、run-until-k、dense rescue；
- 调整positive threshold或追加effect-size gate；
- 直接修改joint energy/fertility split、one-slot semantics、carrier selection、capacity priority；
- 扩population cap、density、world geometry、mating radius；
- mate search/preference、lineage/semantic/fitness selector；
- 把9个negative source扩写为一般harm claim；
- Selection、V7或catalytic screening。

Selection/V7继续HOLD。

## 8. Next P0

下一合法动作：

`REVIEW_LOCAL_RECIPROCAL_JOINT_REPRODUCTION_DESCENDANT_ANCESTRY_EXPRESSION_LEVERAGE_SOURCE_FIRST`

这是 **zero-Simulation / source-first / frozen-raw-only** review。它先分解event-level transaction expression与后续descendant leverage，解释为何“更多成功acting parents / 更多two-parent ancestry events”没有稳定形成living descendant ancestry优势；在此之前不准入新的mechanism change或fresh scientific panel。
