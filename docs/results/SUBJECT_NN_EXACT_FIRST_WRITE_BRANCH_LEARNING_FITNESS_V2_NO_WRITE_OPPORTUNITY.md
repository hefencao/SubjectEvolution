# SUBJECT-NN exact first-write Learning→fitness v2: no-write opportunity boundary

状态：**NOT QUALIFIED / INCONCLUSIVE OPPORTUNITY — 0/16 evaluable, 16/16 no first write**。Selection 与 catalytic screening 继续 `HOLD`。

## Frozen identity

- source commit：`7b00dd991742f3e531340cbc1009afbcd9f8f115`
- target：`b4393b260a916655d7aada328b5d70db8c077b53fd425b0b04c01a18d3e01f2a`
- target file SHA：`7444ba7eb3c0326cd10ed52ce508dd808df3f8da941da349e5c8cb5bb3322f3e`
- fresh seeds：`98001..98016`；A=`98001..98008`，B=`98009..98016`
- source-search / branch-followup：`128 / 256`
- execution：requested/resolved `--max-workers 16`，seed subprocess isolation
- completeness：16/16 final、16/16 raw report、16/16 seed manifest、0 partial、0 seed stderr error
- assessor：single-use independent raw-only，1 次，rc=0

## Result

| cohort | evaluable | identified | invalid | supported |
|---|---:|---:|---:|:---:|
| A | 0 | 0 | 0 | no |
| B | 0 | 0 | 0 | no |
| total | 0 | 0 | 0 | **inconclusive** |

16/16 assessed seed 都是 `CENSOR_NO_FIRST_WRITE_OPPORTUNITY`。每个 seed 完整运行 128 source ticks，但 `branch_created=false`，所以 branch follow-up 为 0。没有 seed 进入 B0–B5 scientific branch contract。

因此 `0 identified` **不是** Learning→fitness mediation negative：分母本身是 0 evaluable。panel 的 frozen status 正确为 `NOT_QUALIFIED_OR_INCONCLUSIVE`。

## Artifact identity

- artifact manifest canonical SHA：`aa74db8d4dc3c0ae5b033ae31a5c78b4c1c3950a253ac1f073da89dcef78f02f`
- artifact manifest file SHA：`041b0b0181e18be787f89d76dda10c00bbb7731c9cc25e19950dcd9037a4179c`
- panel canonical SHA：`98c7ae1d796879d832dab5842928eacd89c6a4bb8d2baa35e056b114c0c5b63c`
- panel file SHA：`37465c0f2c866b1ec3d6f34c3e2bce1a04554965a1c191bd12ece2eaf937277f`
- external root：`/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_first_write_learning_fitness_branch_v2`

## Interpretation boundary

v0.304 general ordinary lifetime Learning qualification保持 development-qualified：同样 128-tick lineage horizon 下曾有 14/16 evaluable、仅 2/16 no-write。当前 exact-branch source 的 16/16 no-write 因而形成新的 source/config opportunity discrepancy，但尚未定位 owner。

不得用本结果事后延长 horizon、追加 seeds 或改 B0–B5。下一步先做 source-first 对照审计，比较 general Learning 与 exact-branch 的真实 source config / feedback-plasticity write path；实验的目的仍是检验和调整通用神经网络，而不是为通过本 panel 实现窄能力。
