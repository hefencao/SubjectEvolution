# Subject heredity：local reciprocal accepted-REPRODUCE opportunity 冻结结果

状态：**COMPLETE / SINGLE-USE 401XXX / PRIMARY NONZERO / SUPPLY SPARSE (DESCRIPTIVE) / RECOMBINATION OFF / RUNTIME PAIRING + Selection + V7 HOLD**

本文件是 v0.471 机会审计的唯一冻结数值叙事 owner。预注册与执行代码保持在 `docs/迭代/v0.471_local_reciprocal_accepted_reproduction_opportunity预注册.md` 和 `studies/heredity_local_reciprocal_reproduction_opportunity_v1/`；后续设计不在本文件展开。

## 1. 执行完整性

预注册 commit 为 `0fe9395ed12b729e89dd8d7bfdaa36a48eb0a18e`。正式执行前再次确认：`HEAD=main`、worktree clean、target/source identity exact、external single-use result root 不存在。随后只启动一次 frozen runner，使用 `--max-workers 16` 执行 16 个固定 seed × 256 ticks；同一 runner 自然以 exit code 0 收口，没有 restart、seed rescue、horizon extension、context replacement 或单 seed 补跑。

- target canonical SHA：`d350ea05d03a470647ad2727ab3dfe1df70af5a834a0781a4752a2a0ead86616`
- target file SHA：`cfc46edbf6b4c2718a20a546eb13893d33030b1782278bb6f58f7f2b8b71c1f3`
- raw result canonical SHA：`2e371b5e8ecd1fa5bd07efe78dcbeeee8b0777a0b5b3eadb11b918c5be0779ff`
- raw result file SHA：`445b361e615258bdb4a33f16e7d0b0fbbaac763ac9b153a23377d4e71ace16a4`
- tracked summary canonical SHA：`4b3c9a96cfe272e4176c4ef926919ef32b00bba9724dec105b4ef80f8422e8b5`
- tracked summary file SHA：`f5c14cb30692dcbfc64498fc8b2a2fb58b82beb19505303026fa2ac1a1e87b3e`
- Simulation runs：`16`
- Simulation step calls：`4096`
- recombination：OFF
- `GeneticParentage` writes：`0`

external raw result 位于登记的 project-external root；checkout 内由 `result_summary.json` 和 post-exec contract 保留足以重建判定的 checksum/lineage 与聚合证据。

## 2. Primary natural SubjectVM context：非零，但很稀疏

Primary `natural-subjectvm-inheritance-baseline` 的 8 个 seed 合计：

| 指标 | 结果 |
|---|---:|
| accepted reproduction actor-ticks | 358 |
| local accepted-reproduction pair edges | 2 |
| pairable accepted actor-ticks | 4 |
| canonical one-to-one pairs | 2 |
| paired/pairable actor fraction | 1.11731843575419% |
| ticks with canonical pair | 2 / 2048 |
| seeds with canonical pair | 1 / 8 |

只有 `401108` 出现 canonical pair：43 个 accepted actor-ticks 中有 4 个 pairable actor、2 个 canonical pair，分布于 2 个 tick；`401101..401107` 全部为 0。

因此冻结 zero/nonzero 合同给出的分类是 **`PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY`**。这里的“sparse”只是对供给尺度的描述：预注册没有定义“多少 pair 才算足够”的阈值，所以不能在结果后把 1.12% 或 1/8 seed 重新解释为一个新的 FAIL 门。

## 3. Auxiliary dense ordinary context：更常见，但仍是稀疏事件

Auxiliary `ordinary-dense-replay-encounter-scale` 的 8 个 seed 合计：

| 指标 | 结果 |
|---|---:|
| accepted reproduction actor-ticks | 1339 |
| local accepted-reproduction pair edges | 16 |
| pairable accepted actor-ticks | 32 |
| canonical one-to-one pairs | 16 |
| paired/pairable actor fraction | 2.389843166542196% |
| ticks with canonical pair | 15 / 2048 |
| seeds with canonical pair | 7 / 8 |

只有 `401205` 为 0。legacy-lineage 边只作 observer-side 描述：16 条边中 same legacy lineage=3、different legacy lineage=13；它们没有参与 pairing。

Auxiliary 只说明 encounter scale 对机会量有明显影响；按预注册，它既不能救一个 primary zero，也不能把 primary 的任何 supply level升级成 runtime 资格。这里 primary 自身已经非零，所以它只作为“更密 ordinary context 下机会更常见”的尺度参照。

## 4. 这次结果真正关闭了什么

它关闭的是一个很窄但重要的问题：**在当前自然 SubjectVM low-density inheritance baseline 里，双方都已经通过 ordinary REPRODUCE eligibility/capacity 后，局部 periodic 3×3 邻域内的 role-neutral reciprocal one-to-one opportunity 并非严格为零。** 因而不能再把“自然 reciprocal coparent 完全没有任何供给”当作当前事实。

同时，数据也表明这种供给在 primary 中非常间歇：2048 tick 只有 2 tick 出现 pair，且集中在 1 个 seed。这个尺度足以要求后续工程/科学审查把 encounter scarcity 当成真实约束，而不是把“nonzero”偷换成“生产上已经足够”。

## 5. 没有被授权的结论

本结果**不**支持以下升级：

- 不证明 two-parent recombination 能改善 fitness、学习、Goal、知识传播或更高层主体能力；
- 不证明当前 local reciprocal opportunity 的频率足够支撑稳定 evolutionary selection；
- 不授权 natural runtime pairing；
- 不授权把 single-parent Birth 批量 ABI 直接改成全量 two-parent；
- 不允许用结果后扩 radius、增加 passive/global donor、调 density/world geometry 或加入 semantic/social/knowledge mate selection；
- 不授权 Selection 或 V7；
- 不把 legacy `lineage_id` 当 recombinant ancestry。

冻结分类只把“绝对零供给”排除掉。供给尺度、mixed 1/2-parent ABI 与 ancestry-aware measurement 仍属于独立 source-first 决策域。
