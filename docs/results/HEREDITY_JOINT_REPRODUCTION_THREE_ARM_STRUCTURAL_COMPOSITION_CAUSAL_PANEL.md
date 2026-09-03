# Joint reproduction three-arm SubjectVM structural-composition causal panel

本文件是 v0.504 preregistration + v0.505 single-use raw execution 的冻结 scientific assessment owner。formal raw root 不重跑、不替换 source、不扩 window。

## Frozen identities

- target canonical: `6bb5a71dc4b93459e9dd8da21ad8fb791c486d991457a2f35102d6282fa37500`
- target file SHA-256: `9b8b74c7b54550a04c3d6e7791fa28c689a583232d5368ebd251af3c46758ff9`
- assessment canonical: `b7dbece5bce566b7cf8e66b43feb7018263d1ecb2a15e84be54caa6343f97408`
- assessment file SHA-256: `bec4ed7724ecf00a4c93dcecfa6bbb78c0b4edd592c668d223fdec00486f7f42`
- artifact-manifest canonical: `dd57eaa13ab40ef1486e3ba31bb85213da24690267f9a9a8f88f61c4ee8c309d`
- artifact-manifest file SHA-256: `f7cad88fd8a9bc431393d3dab47dacc108dec0dd923664ee369d9c7b51bd4e72`
- sources: `413101..413132`, 32/32 complete；world steps=`92893/131168`。

## Preregistered primary

common-exposure support充分：`26/32` source 在固定1024-step exposure window内出现 effective joint exposure，超过预注册 minimum 8。

Primary `D_SG = J - J-SH0` 在 **all 32 source 上全部精确为 `0.0`**：

- positive all-source `D_SG`: `0/32`；预注册要求 `>=24/32`；
- median `D_SG = 0.0`；要求 `>0`；
- exposed-only `D_SG` mean=`0.0`、median=`0.0`；
- classification=`COMMON_EXPOSURE_SUPPORTED_POSITIVE_SUBJECTVM_STRUCTURAL_COMPOSITION_EFFECT_NOT_QUALIFIED`。

因此，**development-grade positive SubjectVM structural-composition contribution 未资格化**。这不是 supply/support 不足导致无法判方向：support 已充分，primary 是明确的 exact-null panel。

## Decomposition

secondary `D_full = J-I`：all-source mean=`+0.05078125`、median=`0.0`；只有6/32非零，其中5正1负：`413102 +0.5`、`413114 +0.25`、`413118 +0.125`、`413121 +0.5`、`413123 -0.25`、`413126 +0.5`。

`D_remaining = J-SH0-I` 的 all-source mean/median 与 `D_full` 完全相同；逐 source decomposition identity成立。换言之，这个 formal endpoint 上 J 相对 I 的所有已观测差异都保留在 J-SH0，**没有任何增量可归到 SubjectVM structural composition**。

J-SH0 在26个 exposed source 中都至少应用一次 cut，累计60个 joint newborn；assessor没有按 cut byte-effectiveness、hidden genotype/structure、lineage、fitness 或 outcome 做 censor/selection。runner已记录的 J 与 J-SH0 outcome summaries逐项完全一致，唯一不同的 summary 字段是 structural-cut applied count。

## Claim boundary

本结果支持的最强结论是：在当前 standing variation、role-neutral joint access、固定 all-source regime 和 landmark+1024 descendant-ancestry endpoint 下，SubjectVM two-parent structural composition 的 causal contribution为 panel-level exact null；它**不能**证明 structural recombination 在所有分布/时间尺度上永远无用，也不能隔离 BODY heredity 的贡献。formal runner只记录 cut applied count，没有记录每次 cut 前后 structural byte-delta，因此 exact-null 仍可能来自 natural structural contrast不足 / cut多为byte-no-op，也可能来自 byte-effective结构差异在本 endpoint 上没有传播。

历史 v0.502 的26/26 landmark、608个 SubjectVM structural elements全同使“contrast starvation”成为首要解释，但不能直接替代对本 fresh 413xxx raw checkpoint 的审计。下一步必须先做 zero-Simulation frozen-raw null attribution，再决定是否需要 mutation/development/mixing 等新机制；不得从 null 结果直接修改 matcher、radius、density、mutation 或 hidden-genotype selection。

### Secondary instrumentation caveat

raw `seed_result.landmark.{I,J,J_SH0}_birth_count` 在 runner 中是在 follow-up结束后读取 `last_birth_allocation.size`，名称误称为 landmark birth count。independent assessor没有读取这些字段，primary/support/decomposition/cut-count均不依赖它们；因此本 formal primary 不受影响。该三字段不得用于后续科学解释，也不授权 formal rerun。

## Decision

Selection/V7继续 HOLD。下一 P0 仅 `REVIEW_JOINT_REPRODUCTION_THREE_ARM_STRUCTURAL_COMPOSITION_NULL_ATTRIBUTION_SOURCE_FIRST`：只读现有 frozen raw/checkpoint，零 `Simulation.step()`，量化 treatment-start SubjectVM structural contrast 与可从保存工件直接识别的 cut-effectiveness边界；不重跑413xxx，不改 formal target，不根据 hidden contrast retroactively删 source。
