# SubjectEvolution 当前项目状态

版本：**0.290.0**

当前 machine state 唯一入口是 `state/governance_manifest.json` 与 canonical registries。跨迭代功能/价值导航见 `docs/alignment/SUBJECT_CAPABILITY_VALUE_MAP.md`。

稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前任务

v0.873 已把首次 exact8 source-conditioned E/F panel 的single-use execution永久收口为 **EXECUTION_INVALID_NO_RERUN**。v1 root已consume；8/8 E raw完成（1048 logical steps），8/8 F在pre-readout统一因hidden-assignment key alias `F_raw_coordinate` vs旧helper `F_fixed_raw_coordinate`失败。没有完整raw panel，也没有assessment，因此没有E/F donor representation科学结论。

active experiment：`EXECUTE_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_RAW`；next=`REVIEW_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_EXECUTION_INVALID_SOURCE_FIRST`。

## 2. 当前功能边界

| 功能层 | 当前判断 | 处置 |
|---|---|---|
| operation → settlement → native write → future compute | exact source-conditioned已关闭 | ENABLER |
| exact8 E/F source/profile/apparatus | 已关闭 | ENABLER |
| v1 E/F executable prereg | valid，但single-use execution已invalid consume | FROZEN / NO RERUN |
| v1 E/F raw | E 8/8 partial；F 0/8因runner ABI bug | **NO SCIENTIFIC VERDICT** |
| donor E/F heldout structured representation | 未被合法测试完成 | **当前最前科学边界** |
| receiver transfer / X/Y→G / fitness / Selection | donor未资格化 | HOLD |

## 3. execution-invalid authority

- prereg commit：`e8a1a4c3b1676855a569f374dc78e32af1d9d0a1`
- target canonical：`56b862448ec54ee75f72d62d0c088cbb4ced6a97593d798e741050be74900d3a`
- invalid closeout canonical：`35b30e7e5b67e14fa59472c74f92a049cf80870b676cc96aaa543fddcccd306e`
- consumed root：`/home/unkloser/projects/SubjectEvolution-results/knowledge_conditional_ef_donor_representation_v1`
- assessment：不存在，且不得对partial E补做assessment。

## 4. 下一动作

只做source-first invalid review。若确认错误纯属study-local key ABI，replacement也必须新建v2 study、新fresh E/F seeds、新single-use root，并在canonical prereg前增加zero-step F-helper contract check；科学合同本身不得因本次invalid改变。v1禁止修补/补跑/pooling。
