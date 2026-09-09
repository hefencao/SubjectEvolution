# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.966 已完成 operation-codebook / dynamic parameter-choice source-first 审查。关键结论不是“E/F 需要一个新 decoder”，而是确认了一个更一般的 output-representation gap：ordinary Action 本来就是 `SubjectGraph continuous potentials → policy logits → physical mask → categorical Action`，并不要求 internal exact-one codeword；但 parameterized target/argument 仍要求 fixed exact-positive candidate ports。

现有 owner 均只覆盖部分职责：ObjectiveItem 保存 action/target/argument/outcome provenance，却在 current86D profile 中故意不把 candidate-context echo 回 graph；signal target projection 是 disabled、SIGNAL-specific 且仍为 one-port-per-slot 稀疏几何；subject-object slot/channel scorer 属于独立 inherited policy owner；fixed-first partner 不是 evolvable cognition。没有一个现有 owner完成统一的 `graph state → bounded physical field scores → mask/sample → target/argument/value → settlement → exact causal credit`。

因此本轮只准入下一**设计单元**，不准入 shared mechanism。必须比较 dense per-field heads、low-rank latent→field readout、option-conditioned shared scorer，并同时设计 exploration、continuous value、causal eligibility/Learning credit、pre-mask hypothetical evaluation 与 ThoughtToken/Knowledge 分离。

active experiment：`REVIEW_GENERIC_SUBJECT_VM_OPERATION_CODEBOOK_AND_DYNAMIC_PARAMETER_CHOICE_REPRESENTATION_SOURCE_FIRST`

next：`DESIGN_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT`

## 2. 当前网络结构

- unified Subject Graph production cognition input仍是既有86D fact-only schema；ObjectiveItem world feedback可见，但candidate Action/argument、target/parent/relation derived echo在current profile中关闭。
- ordinary Action output由多个graph node连续累加到8维potentials，再进入existing policy logits与counter-based categorical sampling；physical mask由runtime拥有。
- ThoughtEvent/trace token宽24；legacy parameterized candidate仍把24D surface作为fixed operation codebook的一部分：8 Action ports、5 argument ports，并要求exact-one/at-most-one positive。
- final intent merge不让candidate重选Action：只有candidate Action与ordinary sampled Action一致时，target/argument才附着。
- ObjectiveItem已持久保存parameter/outcome provenance；working-set stable identity与world actuator parameter resolver继续有效。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| ordinary Action continuous evidence → discrete choice | existing production route | FOUNDATION / reuse pattern |
| autonomous full operation + dual parameter local Learning | v0.897 dual write19/19 | POSITIVE component |
| same-slot learned heldout reuse | v0.898 full candidate6/19 | POSITIVE bounded |
| axis-complete literal donor vocabulary | deep U0 262,144 births：E/F complete均0，max alternatives=2 | UNQUALIFIED / stop same-geometry search |
| existing dynamic target/argument owner | ObjectiveItem / target projection / object scorer各只覆盖部分 | **GAP SUPPORTED** |
| structured operation-field readout architecture | v0.966准入设计比较，尚未选实现 | **ACTIVE DESIGN** |
| controlled receiver learned-content use | v0.904/v0.906 7/7 | POSITIVE component |
| directional communication Selection | C8e 4/8 vs gate7/8 | CLEAN NEGATIVE / HOLD |
| E/F H128, T/P/R/C/G | field readout/representation未关闭 | HOLD |

## 4. 下一动作

设计 general graph-owned structured operation-field readout。至少比较 dense per-field heads、low-rank latent→field readout、option-conditioned shared scorer，不能先挑一个看起来最容易过E/F的方案。设计必须保持 ordinary sampled Action authority；runtime只允许提供physical option descriptors/masks与counter-based sampling，不得用residual、hidden X/Y、historical success或observer outcome排序semantic utility。target slot必须 permutation-equivariant，raw channel只代表physical ABI；continuous value与categorical coordinate分离。还必须把exploration、sampled-choice causal eligibility、Learning/credit、pre-mask hypothetical evaluation以及24D ThoughtToken/Knowledge packet解耦一起冻结，再决定是否需要shared implementation。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。当前v0.915属于`[EVOLVE-SUBJECT]`，shared engineering已FULL accepted；下一单元回到`[MAIN-EXP]` source-first scientific activation review。
