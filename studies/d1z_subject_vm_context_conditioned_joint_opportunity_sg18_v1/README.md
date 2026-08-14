# SG-18：context-conditioned joint opportunity learning prerequisite

SG-17 已证明错峰生态机会本身仍不足：如果 lifetime learning 直接写 context-global Action bias，强 HARVEST preference 会在 reproduction season 抢占 categorical probability mass。SG-18 不新增 runtime，而使用现有 Subject Graph：

- `local-resource-ratio-0 → learnable edge → HARVEST`；
- `body-fertility → learnable edge → REPRODUCE`；
- 两条 edge 使用现有 sampled-policy eligibility / lifetime forward-gate delta；
- acquisition/reproduction 的 fixed-positive graph-owned readout 仅作 controlled middleware；
- opportunity schedule、资源/throughput 守恒、reproduction season 与 SG-17 corrected fixture 相同；
- 不测试 de-novo value，不改变 shared runtime/config/checkpoint。

development 事前 gate：intact 两条 context edge delta 都 `>0`、write-cut 都 `=0`，acquisition-window HARVEST success 与 accepted births intact/cut 都 `>=1.25×`。两独立 development seed 重复后才冻结 formal target；不调 learning/readout/season/resource 参数救援。

## Development / Formal

Development seeds `28111/28112` 均通过事前 controlled gate：acquisition success leverage=`7.47× / 8.19×`，birth leverage=`2.22× / 2.16×`；两条 context edge delta 均为正，write-cut 为 0。随后冻结 formal seeds `28201..28208`、required=`7/8`、两类 leverage 均 `>=1.25×` 的 target，不再改 fixture 参数。

Formal 使用显式 `--max-workers 4` 的 arm-level resumable panel；worker 数只属于 execution metadata。最终 `8/8` source 通过：acquisition success leverage=`7.6555～9.3745×`，birth leverage=`2.2541～3.3587×`；acquisition edge delta=`1.9246～2.0381`，reproduction edge delta=`0.3622～0.4865`，write-cut 全为 `0`。

正式状态：`QUALIFIED-CONTEXT-CONDITIONED-JOINT-OPPORTUNITY-LEARNING-PREREQUISITE`。该资格只证明现有 objective context input + ordinary edge eligibility/plasticity 足以让两个错峰机会同时形成可用 lifetime preference；fixed-positive value middleware 仍只是诊断层，不资格 de-novo value system。下一门才允许在同一 context-conditioned graph 上把 readout gate 从 neutral founder 交还 ordinary mutation + lifecycle selection。
