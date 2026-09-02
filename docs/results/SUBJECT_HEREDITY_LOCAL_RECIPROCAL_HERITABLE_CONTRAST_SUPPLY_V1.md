# Subject heredity：local reciprocal direct heritable-contrast supply v1 冻结结果

状态：**COMPLETE / SINGLE-USE 407XXX / NONZERO DIRECT HERITABLE CONTRAST OBSERVED / SUBJECTVM STRUCTURAL CONTRAST 0/608 / NO ADEQUACY CLAIM / Selection + V7 HOLD**

本文件是 v0.483 fresh observer-only supply panel 的唯一冻结数值叙事 owner。预注册合同仍由 `docs/迭代/v0.483_fresh_local_reciprocal_heritable_contrast_supply预注册.md` 与 `studies/heredity_local_reciprocal_heritable_contrast_supply_v1/target.json` 持有；本结果不修改 frozen seed、horizon、baseline、pairing rule、生态或运行时。

## 1. 执行完整性

预注册 commit=`6c8a3181170c54741e497e683e1a1d4218be20b4`。正式执行前 canonical main、target/source identity、clean worktree 与 single-use result-root absence 均重新验证。随后只调用一次 `run-panel --max-workers 16`：

- frozen sources：`407101..407132`，32/32；
- fixed horizon：1024 ticks/source；总 world steps=`32768`；
- target canonical=`e4512cfcf9327518031455728ebe35f42d058810e9cfacb744dcda41d0b48053`；
- target file SHA=`5df08f4a1eae94d86e1950aed80f8bc6260ace4c0764df6f7861dc7e87b4cb96`；
- final source artifacts：32/32；partial=0；child stderr nonempty=0；
- `execution.json` file SHA=`1998ab4fd108d0b92ed6df76cd0c16c7c954a7bc4ca62e07da30cf4bc096fdbc`；
- automatic resume/rerun/overwrite、source replacement、window extension、run-until-k、dense rescue：均未发生；
- runtime `reproduction_genetic_exchange_schema` 保持 `disabled`，prospective pairing 只由 observer 调用 production pure transform，不写 genetic parentage。

32/32 final 且 0 partial 后，独立 raw-only assessor 只调用一次。assessment canonical=`2fc90215c10937438175720e1478e41eef80f28f14d12b1cfee3db9a7a92cdbc`，file SHA=`5d647e0bb87b87edcade8213b82fed414224fa6c54d9054554f220350128494e`。tracked result summary canonical=`471dfc61b337d7762c4a850d6a172134b19599ad1d97742d6007c261e5c9b312`，file SHA=`058bfc394639d2e5de0f8df053fd1e2a35ea9f4b06cff536bd0d261286e46c80`。

## 2. Canonical pair supply

固定 32×1024 panel 内共有：

- accepted reproduction actor-ticks=`1750`；
- canonical reciprocal pair events=`7`；
- seeds with pair=`7/32`；
- ticks with pair=`7`。

每个 pair 都先由 production local reciprocal transform 仅按 accepted actor geometry/stable identity 冻结，之后 observer 才读取 genotype / SubjectVM；因此下述 contrast 没有反向参与 mate eligibility。

## 3. BODY contrast：非零，但幅度很小

7 个 canonical pair 的 BODY differing-locus counts：

`[2, 5, 1, 2, 0, 2, 4] / 136`

分布：min/median/max=`0 / 2 / 5`；**6/7 nonzero**，1/7 exact zero。由此可以排除“fresh accepted reciprocal pairs 的 direct heritable contrast 必然全部 exact zero”这个过强解释。

但本预注册没有 adequacy threshold，所以 `6/7 nonzero`、median `2/136` 不能被结果后改写成“mixing 已充分”。它只说明 BODY 上存在稀疏可交换差异。

## 4. SubjectVM structural contrast：7/7 全零

同一 7 个 canonical pair，按完整 `SubjectVMStorage.structural_array_names()` 608-element hereditary surface 比较：

`[0, 0, 0, 0, 0, 0, 0] / 608`

因此：

- SubjectVM structural nonzero pair=`0/7`；
- SubjectVM structural diff min/median/max=`0 / 0 / 0`；
- 唯一 exact-clone pair 是 BODY=0 且 SubjectVM=0 的 `407123@tick45`。

这与 v0.482 的全局 standing variation 观察并不冲突：全局不同 branch 可以相差很多，但实际进入 local reciprocal accepted-reproduction pair 的 endpoints 仍可能在 SubjectVM structural heredity 上完全相同。当前 unresolved 问题因此更精确地落在 **standing variation → local accepted-pair mixing/transport** 与 **production endogenous structural diversity generation** 的区分上，而不是“全局没有 variation”。

## 5. Legacy lineage 只作描述

7/7 pair 的 legacy `lineage_id` 相同；different-lineage pair descriptive count=`0`。这与前述 local assortment 一致，但 **lineage 不参与 pairing，也不拥有科学判据**。本结果不授权 kin avoidance、lineage-aware mate choice 或 genetic-distance preference。

## 6. 冻结 classification

独立 assessor 的正式分类是：

**`CANONICAL_PAIRING_OBSERVED_NONZERO_DIRECT_HERITABLE_CONTRAST_SUPPLY`**

原因仅是 7 个 canonical pair 中至少一对存在 BODY 或 SubjectVM direct contrast；实际是 BODY 6/7 nonzero、SubjectVM 0/7 nonzero。

冻结解释同时声明：

- `adequacy_threshold=null`；
- `adequacy_claim=false`；
- `fitness_effect_claim=false`；
- `automatic_mechanism_change=false`；
- `selection_qualification=false`；
- `V7_authorized=false`。

## 7. 当前科学判断

本 panel 排除了一个过强解释，但没有关闭 mixing bottleneck：

1. **“canonical local reciprocal pairs 永远没有任何 direct heritable contrast”**：不成立，BODY 6/7 nonzero；
2. **“当前 reciprocal pair 已经获得丰富可交换 SubjectVM 结构 variation”**：不成立，本 panel 7/7 为 0/608；
3. **“只要 direct contrast 非零就足以重新跑 fitness/Selection”**：未被本实验检验，也不被预注册允许；BODY 差异幅度小且 SubjectVM structural treatment仍为空，adequacy 未定义。

所以不能从本结果直接选择 mutation、dispersal、radius/density、donor/search/preference 或 latent ownership 中任何一个方案。下一步必须先用 zero-Simulation result review 把 **BODY-only sparse contrast、SubjectVM zero structural contrast、全局 standing diversity 与 local same-lineage assortment** 放到同一个 source/owner 比较中，再决定最小机制审查方向。

## 8. 明确不授权

本结果不授权：

- 重跑/扩展 407xxx、替换 source 或增加 horizon；
- 根据 7 pair 的稀疏度结果后扩大 radius、density 或 world geometry；
- passive/global donor、active mate search、kin avoidance、lineage/genetic-distance preference；
- 直接提高 BODY/SubjectVM mutation、打开新的 developmental owner、offspring/adult dispersal；
- 直接实现 latent ownership；
- 回跳 ancestry/fitness panel、Selection、V7 或 catalytic screening。

knowledge propagation 仍是独立高优先级 emergence bottleneck，不由本 heredity supply 结果改变。

## 9. 下一 P0

下一合法动作只有：

`REVIEW_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_RESULT`

该 review 必须 **zero-Simulation / existing-raw + source-first**。它要比较 v0.482 的 global standing variation、当前 407xxx BODY-only sparse contrast / SubjectVM zero contrast、production birth mutation/development owners、birth/adult spatial transport 与 local pairing geometry的责任边界；在该 review 之前不准入任何 repair 或新 panel。
