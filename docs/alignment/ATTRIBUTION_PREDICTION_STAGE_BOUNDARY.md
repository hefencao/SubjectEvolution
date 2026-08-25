# Attribution / prediction stage boundary

> **ACTIVE ALIGNMENT AUTHORITY。** 本文件只规定 ThoughtEvent attribution 与 prediction、generalization、topology 之间的跨迭代阶段边界；不保存版本、seed、target、panel、结果数字或当前实验安排。

## 1. 本文档职责

本文档防止 attribution 资格被静默扩展成 prediction、generalization 或 topology 资格。它只保留长期解释边界；冻结结果和具体合同由 `docs/results/`、`docs/迭代/` 与 machine registries 负责。

## 2. Attribution 能力边界

归因研究的稳定目标不是把网络改成某个 benchmark 的最优形态，而是测清现有 Subject Graph、ThoughtEvent、graph-owned modulation、eligibility 与 plasticity 能形成的归因能力边界。

因此：

1. 不为了通过某个 gate 增加 prediction layer、selector 或专用 network owner；
2. 不把 probe 的离散读数误写成主体内部必须选择某个 ThoughtEvent；
3. 不以 secondary/nonprimary credit 非零本身判失败；
4. 优先使用 observer、intervention、identity、permutation、cut 和 ordinary world reversal 区分现有表示的能力边界；
5. negative 首先定位现有机制的失败边界，不自动触发 architecture expansion。

## 3. “归因到哪一层”的语义

多个 ThoughtEvent、retained graph state 和历史 evidence 可以共同参与后续 computation。归因的稳定解释是：当 world causal structure 改变时，主体已有 credit 与 ordinary behavior 的相对贡献应随之重排。

`secondary cause 非零不自动等于串扰`。主体不需要实现离散 winner-take-all selector；observer 可以报告 relative contribution，但不得把 observer 的排序、causal stage、correct Action 或 write target 回灌主体。

归因判断必须区分：

- world 是否真的改变了 causal locus；
- 主体是否获得了合法、延迟、identity-bound 的 evidence；
- eligibility/plasticity 是否沿主体路径改变；
- ordinary policy/world 是否显化了后果；
- observer 是否只做记录与事后审计。

## 4. 架构扩展边界

显式 prediction layer 与 attribution 是不同的研究阶段。prediction、泛化学习和拓扑结构会分别引入 representation owner、target reuse、transfer、拓扑复用与身份生命周期问题，不能为了修补 attribution fixture 而提前合并。

已有通用 substrate 可以被后续阶段复用，但复用不等于资格迁移：bounded recall、neutral context、objective settlement、process assessment、controlled carrier 和 ordinary feedback 都必须保持各自 owner、时序和 claim boundary。

如果 attribution negative 重复出现，先按 A/B/C/D/E 竞争解释复查 exposure、owner、value、selection 和 identifiability，再决定是否存在无法由已有机制解释的新观察；不得直接增加 audit、seed、horizon、density 或 selector。

## 5. 阶段之间的资格边界

资格不得从 attribution 自动跨越到 prediction、generalization 或 topology：

```text
attribution boundary
  → ownership / storage / provenance
  → fixed-topology neutral consequence prediction
  → context-generalized transfer
  → topology variation
```

每一阶段都需要自己的 ordinary task/world consequence、主体路径变化、identity/permutation/cut controls 与独立重复。前一阶段的 component evidence 不自动打开后一阶段。

## 6. 不授权

本文不授权 fixed semantic reward、Goal/stop bit、Q/planner/rollout、candidate comparator、causal-event selector、第二 memory、correct-answer channel、答案回流或用 topology 变化掩盖尚未定位的 attribution 缺口。

长期 owner 只有在跨迭代解释边界确实改变时才更新；单轮结果、临时假设和下一轮方案必须留在对应迭代与结果 owner。
