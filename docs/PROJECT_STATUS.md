# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.967 已完成 graph-owned structured operation-field readout 设计。三类候选都做了source-level比较：dense per-field heads 对 fixed physical enum 合法但不能直接用于dynamic target；low-rank可省storage/compute但rank与option embedding会引入新的几何先验，因此只保留为后续parity-proven优化；一般owner选择 **typed descriptor-conditioned shared scorer**。

核心不是“给E/F一个四分类头”，而是冻结不同physical field应有的不同symmetry：fixed raw/energy coordinate是稳定actuator ABI，可完整暴露所有categorical choices；entity target是动态reference set，必须使用同一shared scorer，slot index与numeric stable ID不得进入semantic score；continuous amount独立于categorical coordinate。统一数学形式为 `q_f = graph_state × graph-owned readout coefficients`、`score_i = neutral descriptor_i · q_f`。

Learning不新增第二persistent learner：field categorical draw复用ordinary Action已有的score-function eligibility数学，再通过current-tick activation causal trace把target/argument component分别映回现有node/edge policy eligibility，之后仍由graph-owned feedback modulation更新existing learned bias/edge gates。pre-mask hypothetical candidate route与final actuation显式拆开，legacy codebook继续作为control。

active experiment：`DESIGN_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT`

next：`PREFLIGHT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT`

## 2. 当前网络结构

- unified SubjectGraph input仍为86D fact-only；ObjectiveItem candidate-context derived echo保持OFF。
- ordinary Action仍由graph continuous potentials叠加到policy logits，再由existing physical mask + counter-based categorical sampler选择；新field readout不能改变Action。
- selected readout设计直接从current graph node state形成field query，不使用24D operation-token coordinate作为parameter code。
- fixed ENUM field完整暴露physical coordinate identity但不带task answer；dynamic REFERENCE field对option rows共享同一scorer，stable ID只在sample后作为sidecar；SCALAR value独立projection。
- existing policy-decision eligibility / causal activation trace / feedback plasticity继续是lifetime Learning owner；首版不新增target/argument learned tensor。
- legacy candidate/pre-mask exact codebook、24D ThoughtToken/epistemic packet、86D input均保持compatibility control。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| ordinary Action continuous evidence → discrete choice | production existing | FOUNDATION |
| literal axis-complete donor vocabulary | deep U0 262,144 births E/F=0 | STOP same-geometry search |
| dense per-field output | fixed enum合理，dynamic reference slot-specific | ENUM special case only |
| low-rank latent field readout | 可压缩，但rank/embedding可能成为新先验 | DEFER optimization |
| option-conditioned shared reference scorer | symmetry/owner/credit合同已冻结 | **SELECTED DESIGN** |
| continuous value | 与categorical coordinate分离 | SELECTED DESIGN |
| field causal Learning | 复用score-function + causal trace + existing plasticity | DESIGN-SUPPORTED / mechanics pending |
| receiver learned-content use | v0.904/v0.906 component positive | POSITIVE bounded |
| directional communication Selection | C8e clean negative | HOLD |
| E/F H128, transfer, G | field mechanism尚未mechanically qualified | HOLD |

## 4. 下一动作

做 zero-world / study-local structured-field readout mechanical preflight，不改shared runtime：验证5-way ENUM不需per-option node host即可全部可达且zero-score为task-blind uniform exploration；REFERENCE row/sidecar permutation exact equivariant且hidden G receiver-room不泄漏；Action output/RNG exact unchanged；target/argument field draws使用独立counter identity；continuous value与coordinate分离；field score-function eligibility可exact重构并分别cut target/argument，且可沿existing causal trace落回node/edge learned target；86D、24D packet、legacy pre-mask route保持exact；最后量化vectorized memory/compute。若这些mechanics任一不成立，不进入shared implementation。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。当前v0.915属于`[EVOLVE-SUBJECT]`，shared engineering已FULL accepted；下一单元回到`[MAIN-EXP]` source-first scientific activation review。
