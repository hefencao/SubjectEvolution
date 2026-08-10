# FB-I3：Subject VM feedback ingress 真实生态 turnover/source-health

本研究不检验 feedback 是否提高 fitness，也不检验强化学习是否已经形成。它只回答：FB-I2 已资格化的 feedback port/gate 遗传变异与内容无关物理成本，在真实 birth/death turnover substrate 中能否持续暴露，同时保持人口与代际周转健康。

## 为什么需要 study-only readout scaffold

clean Subject VM 没有通用 node/edge/output birth mutation owner；FB-I2 只能修改已表达 node 的 `feedback_port/gate`。因此如果所有 node 都未表达，feedback path 在遗传空间中不可达。这里复用 communication C8 已资格化的 standing-variation 原则，但采用更严格的对称 scaffold：每个 founder 只有 8 个同构线性 readout node，分别覆盖现有 8 个 Action output；所有 feedback/input/edge/bias/state 初始均为零或 disabled，所以 source step 对行为严格零贡献。

这个 scaffold **不是演化结果**，也不授权通用 Subject Graph topology evolution。FB-I3 最多资格化“固定对称 Action readout scaffold 上的 feedback→Action mapping 可以在真实 turnover 中发生遗传变异并承担物理成本”。

## 来源与两臂

- 生态 substrate：D1-N 冻结 source config，仅复用 world/environment/entities/information/social/control/functional_modules/physiology；不导入 legacy knowledge/latent optional action router。
- seeds：13801、13802、13803（复用 T18 独立 turnover-safe source panel）。
- shared source：scaffold 已建立，但 evolution/cost 均关闭；先运行 1 tick 并与 Subject VM disabled control 核对 world/action/birth/death exact neutrality，然后保存 shared checkpoint。
- `accounting-only`：启用 FB-I2 mutation，关闭 physical settlement。
- `physical-cost`：启用完全相同 mutation，并使用 `7.8125e-06` / cost unit 的冻结安全尺度。
- 两臂均从同一 seed 的同一 checkpoint 出发运行 480 tick，在 120/240/360/480 记录 D1-N health contract。

中间 soft warning 不提前否决；任何 hard-stop 触发或最终 480-tick required checkpoint 不通过均判该 arm 失败。

## 解释边界

通过只授权 FB-I3 ecological source-health。不得根据 arm 间人口、Action 或 genotype 差异宣称 selection。下一步若通过，只允许预注册一个**固定 scaffold 上的 bounded intact-feedback vs correspondence-shuffle selection panel**；通用 graph topology evolution 仍是独立 prerequisite。

## 正式执行

正式 panel 在当前交付环境中属于长程任务；权威用户本地命令见 `LOCAL_RUN_COMMANDS.md`。formal runner 只改变执行进程边界，不改变任何冻结 scientific parameter。
