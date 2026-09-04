# Current-observed entity-targeted MOVE_SOCIAL common-prehistory causal panel

本文件是 v0.529 prospective preregistration + v0.530 single-use raw execution 的冻结 scientific assessment owner。419xxx raw source 不重跑、不替换、不扩 window；frozen independent assessor 已唯一调用一次。

## Frozen identities

- target canonical: `cd0b83f98227afdeef4098f8845a65943f4d20168504be7c459f9ece1389ce65`
- target file SHA-256: `91281de8f11f61a4e6e86c9a60545dfb18d734368bedd7346c6dc8153eabed4e`
- fresh sources: `419101..419132`, 32/32 complete
- raw execution file SHA-256: `d2599f50bf3bf18dca27962de7e958064ad59324d6543737997f40ec885bf9de`
- raw record identity digest: `6521f632f7d17ccf63e1ad3d708cbda8003136bc257d00c0bc2cc89d0e327f19`
- raw world steps: `41,642 / 98,368`
- assessment canonical: `57bed990b69d2dbc0c73684cd332477e9f805f7108e6cf9bfe78d86b2fe9bbe9`
- assessment file SHA-256: `d15caa56af3c743acdd564430c66175121eb29170b8d2fdf68a6eaa16ab9cabb`
- artifact-manifest canonical: `6378853ea7d8b6c015361a37fa5df47f1ae4148668d08b8f5b6333f95d868e19`
- artifact-manifest file SHA-256: `e409cd7d3ec3a59e32b090bdef5e9cceb84a9fd494dfcff95630ec6ff0f3219b`

## Preregistered support and primary

冻结 1024-step natural steering search window 中，steering-effective exposure source 为 **8/32**，恰好达到 minimum support=`8/32`；因此方向允许被评价，但 natural activation breadth 很稀疏。其余 **24/32** source 按预注册 all-source-zero rule 的 primary delta 精确记 `0`，不得在结果后删除或替换。

唯一 primary：

`D_contact256 = T - C`

arm endpoint 是 landmark natural directed owner→target pair 在 landmark 后 fixed relative ticks `1..256` 中 periodic Chebyshev cell distance `<=1` 的 pair-tick fraction；dead/missing pair-tick 仍记0，不做 post-treatment survival conditioning。

All-source result：

- positive: **7/32**；冻结要求 `>=24/32`
- exact zero: **24/32**
- negative: **1/32**
- median: **0.0**；冻结要求 `>0`
- mean: `+0.0301513671875`
- range: `[-0.07421875, +0.5625]`
- effect-size floor: none

classification：

`COMMON_EXPOSURE_SUPPORTED_POSITIVE_ENTITY_TARGETED_MOVEMENT_CONTACT_PERSISTENCE_EFFECT_NOT_QUALIFIED`

因此，**development-grade positive all-source target-pair contact-persistence effect 未资格化**。support gate通过只表示存在足够的独立 source 来允许方向判定，不会把 8 个 exposed source替代成新的 primary panel；24 个 no-exposure zero 仍属于正式 all-source estimand。

## Exposed-only descriptive mediator

8 个 exposed source 恰好各贡献一个 landmark pair，总 landmark pair=`8`；first effective exposure ticks 为：

`[87, 69, 115, 56, 100, 92, 110, 29]`

作为 **descriptive mediator only**，不是 preregistered qualification gate：

- exposed positive: `7/8`
- exposed negative: `1/8`
- exposed mean `D_contact256`: `+0.12060546875`
- exposed median: `+0.068359375`
- range: `[-0.07421875, +0.5625]`

这说明当前 negative **不能被简单解释为“target bearing 一旦真实表达就没有局部 contact 作用”**。更直接的正式解释是：natural steering activation只覆盖 8/32 source，导致 all-source policy effect远未达到冻结的 breadth+direction 门；exposed-only方向虽偏正，但没有独立预注册资格，不能把本轮结果改写成 PASS。

## Proximal secondary

仅在 exposed source 上汇总的 preregistered secondary：

- detected target-pair contact fraction `1..256` delta：mean=`+0.02978515625`，median=`+0.0078125`，range=`[-0.0234375,+0.17578125]`
- repeated targeted steering events delta：mean=`+4.625`，median=`+0.5`，range=`[-4,+26]`

这些 descriptives 与 exposed-only primary 的正向倾向一致，说明 bearing expression 确实改变了局部 target interaction trajectory；但它们不能救 all-source primary，也不能证明 target choice 是正确的 mate/合作对象。

## Reproduction / ecology secondary

这些 downstream diagnostics 不能救 primary：

- `accepted_reproduce_both_pair_ticks`: mean/median=`0/0`
- `joint_pair_realizations`: mean/median=`0/0`
- `reproduction_accepted_from_landmark`: mean=`+0.25`, median=`0`, range=`[-2,+3]`
- `two_parent_birth_count_from_landmark`: mean=`0`, median=`0`, range=`[-1,+1]`
- `cross_structural_two_parent_birth_count_from_landmark`: mean=`-0.125`, median=`0`, range=`[-1,0]`
- `births_from_landmark`: mean=`+0.25`, median=`0`
- `deaths_from_landmark`: mean=`+0.25`, median=`0`
- `final_alive`: mean/median=`0/0`

所以即使 exposed natural target bearing 对局部 pair contact 呈现描述性正向，本 panel **没有显示它已稳定转换成 joint reproduction 或 cross-structural reproduction**。更不能从这些 secondary 推出 fitness、Selection 或 V7。

## Mechanistic interpretation

本轮最重要的定位不是“movement owner失败”，而是把问题拆成两层：

1. **expression efficacy**：已有 common-prehistory cut、真实 world displacement 与 exposed-only 7/8 positive 提示，一旦 natural steering-effective request真正发生，bearing expression 至少具有可见的局部接触作用；但 formal all-source qualification仍未通过。
2. **natural activation breadth**：只有 `8/32` source 在固定1024窗口内形成 steering-effective natural anchor；由于 no-exposure source必须记0，当前全源效果主要受这一上游供给瓶颈限制。

因此下一步不应结果后把 support floor改成24、延长 search window、换 seed，或直接增强 movement。更低成本的合法动作是只读 frozen raw，把供给漏斗拆成：

`graph target candidate → ordinary sampled MOVE_SOCIAL equality → current-observed/live target → would-be applied → steering-changed → repeated target steering → detected/physical contact → reproduction candidacy/joint realization`

先判断 activation scarcity具体丢在哪一层，再决定是 existing-owner exposure/learning问题，还是确有新的通用 owner 缺口。

## Claim boundary

本 formal 结果支持：

1. frozen apparatus 与 independent assessment identity有效；
2. natural steering-effective exposure达到最低 support，但仅 `8/32`，明显稀疏；
3. all-source positive contact-persistence effect未达到 `24/32 + median>0`资格门；
4. exposed-only `7/8` positive 只能作为进一步 attribution 的描述性线索；
5. reproduction / cross-structural realization没有形成可救 primary 的 downstream证据。

它**不**支持：

- 删除24个no-exposure source或改成 exposed-only primary；
- 延长1024 search/follow-up、替换seed或 run-until-exposure；
- 调 movement speed/cost、sensing/locality、population、reproduction economics；
- 把 hidden structural class/genotype/lineage/fitness变成 target selector；
- 直接准入 mate search / mate preference / free GPS；
- 宣称 target-bearing movement 普遍无效；
- 宣称 heterotypic contact、reproduction、fitness benefit；
- Selection资格化或V7授权。

## Decision

Selection/V7继续 HOLD。下一 P0 仅允许：

`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_NATURAL_ACTIVATION_CONTACT_PERSISTENCE_ATTRIBUTION_SOURCE_FIRST`

该单元必须 zero-Simulation，只读本次 frozen 419xxx raw/assessment，定位 natural activation breadth 与 downstream contact/reproduction conversion 的首个主要损失层。不得 rerun source、reassess、延长窗口、改 gate/参数或引入新的 target/mate oracle；若最终需要新机制，必须另立 mechanism-admission review。
