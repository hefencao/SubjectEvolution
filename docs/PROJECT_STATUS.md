# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.909/v0.910把Knowledge integrated zero上移为generic SubjectVM supply问题：ordinary small-world只有44 births、living max generation=2，而current low-rate feedback+eligibility joint在机械历史中最早generation28。独立PARAM探索随后证明existing Learning runtime在更强generic supply下能于generation2 world真实write，但uniform rate从16×到64×出现明显持续结构churn，因此**没有production mutation-rate winner**。

v0.911确认更基础的founder provisioning不对称：BODY/policy founder在t=0已有可遗传genotype variation；SubjectVM虽然已有41个stable-locus heritable structural fields，fresh founder却始终true-empty。v0.912/v0.913选择并机械资格化“一次role-neutral genesis pass复用现有owner inner proposal”，不新增第二套genome、不写acquired state、U0仍可强制empty。v0.914只准入**default-off shared implementation**，不准入default-on。

当前v0.915 shared implementation已code-complete并通过focused/production-path preflight：

- 新增default-off `SubjectVMFounderInitializationConfig`，无额外概率参数；
- founder seed = run seed + stable entity/subject identity +独立namespace，不消费Simulation RNG；
- 只跳过topology / feedback-ingress / feedback-plasticity owner的outer birth-hit gate，inner proposal不变；
- genesis使用独立accounting，不污染ordinary birth mutation accounting；
- learned delta、node state、feedback history、runtime eligibility value等acquired state仍fresh；
- founder OFF时U0仍true-empty，disabled config identity仍兼容；
- SubjectVM runtime checkpoint从v30推进到**v31**；v30 payload缺新accounting时按0恢复且不重放genesis，v31缺字段fail-closed；
- 相邻shared regressions **48/48 PASS**；implementation preflight **18/18 facts、10/10 contracts**，production Simulation与direct runtime同seed/stable-ID structural parity。

当前状态：**0.291.0 shared implementation 已经 fresh bounded FULL 验证并以 default-off engineering accepted；default-on / production scientific activation 仍未准入。**

active experiment：`IMPLEMENT_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURAL_INITIALIZATION`

next：`REVIEW_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURAL_INITIALIZATION_SCIENTIFIC_ACTIVATION_SOURCE_FIRST`；只做task-neutral source-first activation admission review，零Simulation且不改default。

## 2. 当前网络结构

- 单一统一Subject Graph；4个调度/发育region，总容量16 nodes / 16 edges，region不是固定语义模块。
- `SubjectVMStorage.structural_array_names()`定义41个whole-node/whole-edge heritable fields；single-parent heredity复制这些base alleles，lifetime learned/dynamic state不遗传。
- 新founder initializer只为现有heritable structural surface提供t=0 role-neutral variation；它不是Knowledge网络、SHARE scaffold或第二套genome。
- ordinary descendant mutation仍使用原generic low-rate owner；founder genesis与ongoing mutation的生命周期/accounting已分离。
- ordinary input86D；accepted epistemic suffix为`packet-present + 24D ThoughtToken`，packet-enabled总输入111D。
- `epistemic_readback.enabled=false`，NGLK/GenomeOrganization/two-parent production activation均未由本机制授权。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| parameterized operation / local Learning mechanics | component-level positive | CLOSED mechanics |
| physical learned-content receiver reuse | conditional LIVE/CUT causal positive | POSITIVE conditional reuse |
| integrated natural learned carrier | blocked upstream by shallow generic source supply | PARK |
| low-rate empty-founder de-novo supply | generation-depth mismatch confirmed | MISMATCH IDENTIFIED |
| static mutation-rate repair | supply/churn tradeoff, no winner | PARAM HOLD |
| U0 true-empty founder | scientific unassisted genesis baseline | MUST REMAIN |
| role-neutral founder structural initialization | 0.291.0 shared implementation fresh FULL 64/64，298 core files / 5 shards，default-off accepted | ENGINEERING ACCEPTED |
| production/default activation | no scientific estimand/result yet | NOT ADMITTED |
| two-parent / GenomeOrganization / NGLK | not required for first provisioning | DEFER/OFF |
| fitness / Selection | unqualified | HOLD |

## 4. 下一动作

进入独立source-first科学单元 `REVIEW_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURAL_INITIALIZATION_SCIENTIFIC_ACTIVATION_SOURCE_FIRST`。先冻结task-neutral founder-initialization activation estimand，对比true-empty U0与role-neutral founder standing variation在自然generation 2/4/8上的generic graph/Learning supply、结构churn/retention与物理成本。

该review本身授权 **0次Simulation**，default仍OFF；不得使用Knowledge/SHARE/packet/receiver命中率选择founder prior，不得顺带启用NGLK、GenomeOrganization、two-parent或Selection。只有source-first review独立准入后，才设计activation experiment。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。当前v0.915属于`[EVOLVE-SUBJECT]`，shared engineering已FULL accepted；下一单元回到`[MAIN-EXP]` source-first scientific activation review。
