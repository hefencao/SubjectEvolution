# SubjectEvolution 当前项目状态

版本：**0.290.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.909/v0.910已经把 integrated Knowledge zero 上移为 generic SubjectVM source-supply 问题：固定ordinary development world只有44 births、living max generation=2，而current low-rate generic feedback+eligibility joint在机械历史中最早generation28才出现。sender SIGNAL/pending timing与physical packet链本身已有positive，因此Knowledge局部source/receiver maturation继续PARK。

独立 `PARAM-EXP` `param-exp/natural-depth-subjectvm-supply@df66061d` 完成task-neutral generation2/4/8 calibration，并登记为 **HOLD + important-evidence**。它证明existing Learning runtime在generic supply足够时可以在generation2 world真实write，但静态uniform mutation rate存在明显supply/churn权衡：16×约16.6%结构change、32×约39.2%、64×约74.4%；没有任何rate被选为production default，探索branch不进入main。

v0.911进一步确认founder provisioning不对称：同样24个founder，BODY/policy genotype有3264个非零gene值且24/24 genotype rows unique；current-full-support SubjectVM founder则expressed node/edge、I/O、trace、feedback与plasticity surface全部为0。SubjectVM已经拥有41个stable-locus heritable structural allele fields，后代exact复制它们，而learned/dynamic state不在其中；当前config没有founder/genesis initializer owner。

因此当前active问题不再是“继续调mutation rate”，而是**区分U0 true-empty founder scientific baseline与production founder structural-genotype provisioning职责**。U0继续强制empty；任何production initializer都必须作为新的default-off role-neutral mechanism独立设计/准入，不能复用A1 standing/random scaffold，也不能初始化learned state。

v0.912已经完成representation设计：不新增41套随机founder先验，也暂不增加第二份latent germline；优先复用现有generic topology/feedback/plasticity owner的inner proposal规则，在t=0只执行一次genesis pass并跳过outer `.01` birth-hit gate。后代立即恢复原`.01` ordinary mutation。下一步只做4096-founder study-local mechanical preflight，检查validity/diversity/heredity/dynamic reset与U0 non-regression。

v0.913 mechanical preflight已positive：4096 founders中2643有node、1733有edge、624具generic I/O、735 learning-ready、175 integrated；2644个structural hashes，平均0.65 node/0.42 edge，容量饱和均0。genesis不改任何non-structural/dynamic state，41-field heredity exact，同identity U0仍empty，post-genesis ordinary rates仍`.01/.01/.01`。下一步先审founder prior强度与physical cost，不立即实现。

v0.914 source-first admission确认该prior仍稀疏/多样，current topology maintenance平均约`2.0e-5 energy/activation`；准入**default-off shared implementation**，但明确拒绝default-on。实现必须新增独立founder initialization accounting，不能把genesis计为ordinary birth mutation；disabled/U0/restore/birth语义必须exact，shared变更需版本推进与bounded FULL。

active experiment：`REVIEW_GENERIC_SUBJECT_VM_SINGLE_PASS_ROLE_NEUTRAL_FOUNDER_INITIALIZATION_RESULT_SOURCE_FIRST`

next：`IMPLEMENT_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURAL_INITIALIZATION`

## 2. 当前网络结构

- 单一统一Subject Graph；4个调度/发育区域，每区4 nodes/4 edges，总容量16/16，区域不是固定语义模块。
- `SubjectVMStorage.structural_array_names()`定义41个whole-node/whole-edge heritable structural allele fields；single-parent descendants逐字段继承，lifetime learned delta、node state、feedback history与runtime eligibility value不遗传。
- current founder initialization只建立stable node/edge identity、region/period模板；所有expressed morphology、I/O、trace、feedback与plasticity默认空。
- BODY/policy的EntityState genotype与此不同：t=0 founder按run seed + stable entity identity生成非零、可遗传genotype variation。这个初始化职责不对称正是当前架构审查对象。
- ordinary input仍为86D；accepted epistemic suffix为`packet-present + 24D ThoughtToken`，packet-enabled总输入111D。
- 24D ThoughtToken仍是通用operation ABI；physical packet为role-neutral int16 payload + provenance。
- `epistemic_readback.enabled=false`，NGLK/GenomeOrganization/two-parent production activation均未由当前证据授权。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| parameterized operation / local Learning mechanics | component-level形成、writer、heldout readback均已有positive | CLOSED mechanics |
| physical learned-content receiver reuse | actual donor LIVE7/7、CUT0/7 through physical receipt/storage/ingress | POSITIVE conditional reuse |
| natural sender timing/transport | ordinary SIGNAL+pending与packet freeze已自然发生 | POSITIVE mechanics |
| integrated natural learned carrier | current small-world缺generic Learning substrate/content supply | PARK behind upstream supply |
| current low-rate U0 de-novo supply | natural generation2 vs generic joint first generation28 | MISMATCH IDENTIFIED |
| task-neutral mutation-rate repair | high supply can close Learning but creates increasing ongoing churn；无winner | PARAM HOLD, NO PROMOTION |
| U0 empty founder | 仍是unassisted genesis/external-validity baseline | MUST REMAIN AVAILABLE |
| production founder structural provisioning | 当前没有owner；41-field heritable surface存在 | ACTIVE ARCHITECTURE DESIGN |
| two-parent / GenomeOrganization | shared default-off substrate存在，但不能替代first provisioning | DEFER |
| cross-basis portability / ecological fitness / Selection | 未资格 | HOLD |

## 4. 下一动作

设计 `DESIGN_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURE_INITIALIZATION`，零world比较两种representation：

1. 直接对现有41个heritable structural alleles做t=0 stable-ID-keyed role-neutral initialization；
2. 额外latent germline/development seed，仅在直接初始化无法满足heredity/recombination/validity时才考虑。

设计必须保持：U0 initializer OFF时当前empty-founder exact；不写learned/dynamic state；不保证任何Action/port/motif；无hidden virtual generations；implementation初始default-off。首个mechanical target只看founder variation、validator、exact heredity、dynamic reset与task-neutral natural-depth supply/churn，不看Knowledge competence或fitness。
