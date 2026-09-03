# Inherited natal dispersal common-prehistory causal panel v2

本文件是 v0.518 replacement preregistration + v0.519 single-use raw execution 的冻结 scientific assessment owner。418xxx raw source 不重跑、不替换、不扩 window；independent assessor 已唯一调用一次。

## Frozen identities

- target canonical: `5d2a47c310a5961a916e262b79697cfa1ac6fc06bc80fdabff52a1153fd304c5`
- target file SHA-256: `3cb46974c8723c6ed8b7e09449f73f1dd82d347c4ba7a576999c94b6f5795115`
- fresh sources: `418101..418132`, 32/32 complete
- raw execution file SHA-256: `af18f6825cebc56d5e5fd1baadcbb47fcda3f729e1ac0f89d96163180bbbc7ce`
- raw record identity digest: `0ba0c10ee33bd6679d8629de1e52ca541a7b2bdf37345c5826c7bf5bf3517c0d`
- raw world steps: `66049 / 98368`
- assessment canonical: `688486e5d4d7973938eadf42668a9bed802c95368a18aeaea65536031539b6ca`
- assessment file SHA-256: `bf5fff45fb78cdbf06d1173d429e9387cd91bc96682401ce769a40edb0b0c13b`
- artifact-manifest canonical: `3455c24269b87ed6054d36c0c9f9449b633932d7dc2e4aed3f300f31d6f5063f`
- artifact-manifest file SHA-256: `9a3659e74b6871a8c1a08595c8e19cd5ee66a58bf3e85044b1955768a6517231`

## Preregistered primary

Common-exposure support充分：**32/32** source 在冻结1024-step exposure window内出现有效 first accepted birth，远高于 minimum 8。因此 primary 不是因 exposure/support不足而无法判定。

Primary：

`D_mix = T - C`

arm endpoint 是 `landmark + 1024` 时 alive population 中 production one-cell locality 内存在至少一个不同 SubjectVM structural class alive neighbor 的比例。

All-source result：

- positive `D_mix`: **12/32**；冻结要求 `>=24/32`
- exact zero: **9/32**
- negative: **11/32**
- median: **0.0**；冻结要求 `>0`
- mean: `-0.00537109375`
- range: `[-0.140625, +0.09375]`
- effect-size floor: none
- post-treatment realized dispersal没有被用于 censor/gate

classification：

`COMMON_EXPOSURE_SUPPORTED_POSITIVE_NATAL_DISPERSAL_LOCAL_STRUCTURAL_MIXING_EFFECT_NOT_QUALIFIED`

因此，在冻结 one-cell / neutral-locomotion-cost activation 下，**development-grade positive local structural-mixing effect 未资格化**。这不是“差一点”：all-source direction约为正/零/负三分，median正门也未过。

## Expression support：owner 确实工作

Treatment arm：

- settlement rows: `1669`
- nonzero realized rows: **1669/1669**
- realized displacement sum: `3394.1025606718486` world units
- mean realized displacement per row: `2.033614476136518`
- energy debit sum: `96.97435887633854`
- mean debit per row: `0.05810327074675766`

Control arm：

- expression-cut rows: `1720`
- production settlement calls: `0`

因此 primary failure 不能归因于 natal owner 没有表达、位移长期为零或 support不足。

## Spatial mechanism decomposition

冻结 checkpoints 显示：**natal dispersal 能造成早期 parent-child spatial decorrelation，但这种 decorrelation 没有稳定转化为 heterotypic one-cell contact。**

### landmark +256

Parent-child mean cell-distance delta `T-C`：

- positive `26/32`
- zero `1/32`
- negative `5/32`
- median `+0.359198366645175` cells

Same-class local-edge excess delta：

- median `-0.008468014116961797`
- mean `-0.03718546346626005`

负值表示相对随机标签期望的同类局部聚簇有所下降。

但 different-class one-cell neighbor-fraction delta：

- positive `13/32`
- zero `3/32`
- negative `16/32`
- median `-0.0078125`
- mean `+0.00439453125`

即使后代明显更快离开 parent patch，也没有稳定增加异类一格接触。

### landmark +512

- parent-child mean-distance delta：19 positive / 13 negative；median `+0.14546716003700277`
- same-class local-edge excess delta median：`-0.014915293040293043`
- different-class one-cell access：12 positive / 7 zero / 13 negative；median `0.0`

### landmark +1024

- parent-child mean-distance delta：16 positive / 16 negative；median约 `-0.0018482699333763897`
- same-class local-edge excess delta median：`-0.030561391223155987`
- different-class one-cell access回到 primary：12 positive / 9 zero / 11 negative；median `0.0`

因此最强可支持的机制描述是：**role-neutral isotropic natal dispersal 提供了真实、早期的 spatial decorrelation，但“离开同类斑块”不是“进入异类邻域”的充分条件；随着 ordinary world dynamics继续推进，parent-child distance advantage也衰减。**

## Ecology secondary

这些是 consequence diagnostics，不能救 primary：

- final alive delta：mean=`0.0`, median=`0.0`
- births-from-landmark delta：mean=`-1.59375`, median=`-2.0`
- deaths-from-landmark delta：mean=`-1.59375`, median=`-2.0`
- reproduction-accepted delta：mean=`-1.21875`, median=`-1.0`
- harvested-energy delta：mean=`+113.43040748185012`, median=`+108.10262250900269`
- final mean alive energy：19/32 positive，median delta=`+0.017463516211137176`
- final mean alive integrity：median delta=`+0.0012085232883691788`

这支持“ecological trajectory 被改变”，但不等于 net fitness benefit；birth/death同时下降且 final alive不变，不能用单一库存或 harvested energy替代适应度判断。

## Heredity / reproduction secondary

Panel totals：

- treatment births-from-landmark: `1669`
- control births-from-landmark: `1720`
- treatment reproduction-accepted: `1731`
- control reproduction-accepted: `1770`
- treatment two-parent births: `62`
- control two-parent births: `50`
- treatment cross-structural two-parent births: **3**
- control cross-structural two-parent births: **3**

All-source secondary deltas：

- two-parent birth count mean=`+0.375/source`, median=`0`
- cross-structural two-parent birth count mean=`0`, median=`0`
- landmark-parent living-descendant ancestry mass per parent mean=`+0.203125`, median=`0`

所以 natal dispersal 虽伴随更多 ordinary two-parent transactions，却**没有增加 cross-structural two-parent birth总量**。这与 primary 的 heterotypic-contact未资格化相互一致，但 secondary 不能作为 primary substitute，也不资格化 descendant ancestry/fitness benefit。

## Claim boundary

本 formal 结果支持：

1. natal physical-expression owner在 fresh worlds 中强且普遍地工作；
2. first-birth exposure 32/32，排除 support不足；
3. early parent-child decorrelation 明确存在；
4. preregistered local different-structural-class one-cell access没有 development-grade positive causal effect；
5. cross-structural two-parent birth总量没有 treatment净增。

它**不**支持：

- 直接把 max distance从4调大；
- 调低/取消 energy cost；
- 扩 pairing radius/density；
- 增加 mutation 或 structural mutation；
- 使用 hidden genotype/lineage/structural-class mate selector；
- 直接准入 active mate search；
- 宣称 natal dispersal普遍无用；
- 宣称 ecology/fitness/ancestry benefit；
- Selection资格化或V7授权。

## Decision

Selection/V7继续 HOLD。下一 P0 仅允许：

`REVIEW_INHERITED_NATAL_DISPERSAL_DECORRELATION_HETEROTYPIC_CONTACT_ATTRIBUTION_SOURCE_FIRST`

该单元只读本次 frozen raw/assessment，零 `Simulation.step()`，把漏斗拆成：natal displacement → parent-patch decorrelation → local entity contact density → different-structural-class contact → ordinary/joint reproduction candidacy → cross-structural two-parent realization。先区分“随机离散方向本身缺少 contact owner”与“local density / encounter timing / candidacy / transaction层丢失”，再决定是否需要新的通用 interaction/partner-choice owner。不得从 primary failure直接调 distance/cost/radius/mutation或引入 hidden oracle。
