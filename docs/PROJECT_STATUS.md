# SubjectEvolution 当前项目状态

版本：**0.291.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.964 已完成 alternative-role representation boundary 审查。关键修正是：current physical node capacity 虽为16，但 `max_expressed_nodes=8`；强迫同一 donor 同时预装 E+F 的完整 literal basis 至少9 roles，确实超限，但这不是原始 capstone 要求。v0.820 明确是 B/E 学 X、C/F 学 Y，只有最终 receiver A 必须同时保留/组合 X/Y。

固定 v0.913 founder pool 的 outcome-blind 相邻 two-parent 组合又证明现有 ABI 不是 multi-role hard impossible：2048 pair 中 parent union 有11对 multi-raw、12对 multi-entity，现有 fixed-locus recombination 实际得到2个 multi-raw child、2个 multi-entity child；4个 positive 经真实 compatibility compiler 均 load=0。当前没有理由扩node、加 multi-trace/decoder 或为了 E/F 启用 GenomeOrganization。

active experiment：`REVIEW_GENERIC_SUBJECT_VM_ALTERNATIVE_ROLE_VOCABULARY_REPRESENTATION_BOUNDARY_SOURCE_FIRST`

next：`DESIGN_GENERIC_SUBJECT_VM_SPLIT_AXIS_DONOR_VOCABULARY_SUPPLY_QUALIFICATION`

## 2. 当前网络结构

- 单一统一 Subject Graph；物理容量16 nodes / 16 edges，current topology `max_expressed_nodes=8`、`max_expressed_edges=8`。
- 每个node有一个heritable `node_trace_port`；candidate ABI 的 discrete operation roles仍由现有 trace port family解释，lifetime Learning不retarget该结构字段。
- E-only最低 literal vocabulary约6 roles，F-only约6 roles，均在8-node expressed上限内；same-source双轴9-role要求不再作为 donor qualification。
- current fixed-locus two-parent recombination按whole-node/whole-edge allele组合，并有task-blind compatibility compiler；GenomeOrganization仍是独立default-off relation/organization substrate，不制造missing trace alleles。

## 3. 当前能力边界

| 层 | 当前判断 | 处置 |
|---|---|---|
| autonomous full operation + dual parameter local Learning | v0.897 target+argument dual write 19/19 | POSITIVE component |
| donor same-slot heldout identity reuse | v0.898 learned-dependent full candidate 6/19 | POSITIVE bounded |
| generic multi-role hereditary assembly | outcome-blind fixed-locus recombination可形成2个multi-raw + 2个multi-entity child，4/4 load=0 | POSITIVE mechanical reachability |
| E-donor axis-complete vocabulary + SHARE + Learning-ready | 未资格 | **ACTIVE D supply** |
| F-donor axis-complete vocabulary + SHARE + Learning-ready | 未资格 | **ACTIVE D supply** |
| same-source E+F vocabulary | 非原capstone要求且9 roles > max8 | REJECT assay overconstraint |
| controlled receiver learned-content use | v0.904/v0.906 addressed physical content causal reuse 7/7 | POSITIVE component |
| ordinary directional communication Selection | C8e 4/8 positive，未达7/8 gate | CLEAN NEGATIVE / HOLD |
| E/F/G transfer-composition apparatus | mechanical route已有，但必须等donor D | DOWNSTREAM |

## 4. 下一动作

设计 split-axis donor vocabulary supply qualification。E source与F source允许来自不同结构family，但资格条件必须在hidden X/Y assignment之前冻结：E需四个raw alternatives + SHARE + 至少一个合法target route + generic Learning-ready；F需四个target alternatives + SHARE + 至少一个fixed raw route + generic Learning-ready。优先复用已有 founder/heredity/two-parent frozen evidence，先判断现有历史是否已有足够source；不得按role/答案挑parent、旋转port、调founder/mutation/depth，也不得启GO、扩node或直接跑H128。

## 5. 类型化任务进度树

当前任务类型只表达work unit的主要效果，不承载历史结果：`[MAIN-EXP]`主线科学审查/实验；`[BRANCH-EXP]`竞争探索；`[PARAM-EXP]`参数探索；`[EVOLVE-ENV]`环境语义实现；`[EVOLVE-SUBJECT]`Subject/遗传/SubjectVM语义实现；`[ENGINEERING]`不改变科学模型语义的工程修复；`[DOC-GOV]`文档与治理。当前v0.915属于`[EVOLVE-SUBJECT]`，shared engineering已FULL accepted；下一单元回到`[MAIN-EXP]` source-first scientific activation review。
