# SubjectEvolution 当前项目状态
版本：**0.290.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留会改变当前决策的紧凑摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
v0.849 exact追踪v0.848三条consumer-compatible pair witness：733的SHARE+argument在g232/hit4形成后0 post-hit；841的SHARE+target在g242/hit7形成后0 post-hit；859的SHARE+target在g211/hit4形成后又经历g216/g252两次owner hit，pair保留但始终无argument。

这说明“只差一次mutation”不是可靠解释，但final3 witness不足以判断更深scale或hard gap。

## 2. 当前接受边界
下一步必须先量化冻结256代全1024 structural SHARE cohistory：pair形成、post-pair mutation机会、retention/loss、pair→triple转化。当前不授权新更深grid或机制修改。

## 3. 下一动作
唯一P0：`PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_SHARE_ROLE_STRUCTURAL_COHISTORY_ATTRIBUTION`。只重放v0.844 exact1024×256历史，all1024 denominator，zero Simulation/fresh，结构层统计SHARE+target / SHARE+argument / full triple及post-pair owner-hit转化。

## 4. 类型化任务进度树
- `[MAIN-EXP]`：v0.849 final pair history归因完成；下一步population-wide structural cohistory。
- `[ENGINEERING]`：无shared runtime修改；0.290.0。
- `[EVOLVE-SUBJECT]`：机制准入继续HOLD。
- `[EVOLVE-ENV]`：不改world operator。
- `[BRANCH-EXP]` / `[PARAM-EXP]`：无新竞争探索。
- `[DOC-GOV]`：无治理变更。
