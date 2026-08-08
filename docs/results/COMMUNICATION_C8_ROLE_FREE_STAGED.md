# COMM-C8 去角色通信生态阶段化结果与长程预注册

C8 不把“通信基底可达”“自然暴露”“人口响应”和“自然选择”合并成一次长跑。当前按 C8a→C8b/C8b2→C8c→C8d 分阶段冻结；C8d 正式 12×1920 user-local 面板已经由当前基线代码精确重放 assessment 并资格化，但本文件仍不是自然选择或 fitness 结论。

## C8a：clean-source reachability

C8a 使用新 seed `15501～15506` 检查普通 clean source 是否能从当前空 Subject Graph 进入 carrier、target 或 action-output 通信路径。6/6 source 的初始 expressed node、signal path、target path、action-output path 均为 0；经过一次现有遗传/出生 mutation 后仍全部为 0。原因是既有 signal/target mutation 只能修改已 expressed node，不能从空图创造 expressed node。

状态：`qualified-c8a-clean-source-communication-reachability-blocked`。该结果资格化的是**结构可达性阻塞**，不是“通信不可能”，也不授权通过长程生态运行等待空图自行长出通信。

## C8b / C8b2：role-free standing variation

C8b 首版对所有 founder 使用相同、与环境结果无关的 standing-variation 规则，不分 sender/receiver；但 64-founder 设计没有覆盖 target/output 的全部 active+disabled 状态，成本 gate 也错误假定固定 1 unit/path，因此正式失败并保留为 `c8b-standing-variation-substrate-not-qualified`。没有事后放宽资格门。

C8b2 改用完全不重叠 seed `15521～15526` 和预先可证明覆盖的互素循环，并从冻结 config 读取真实 carrier/target cost units。6/6 通过 stable-ID permutation invariance、输入/输出/carrier/target 覆盖、出生继承、mutation boundedness 与真实成本重建，状态为 `qualified-c8b-role-free-standing-variation-substrate`。

C8b2 bootstrap 是 **study-only standing variation**，不是 evolved result。它只让当前图字段在所有 founder 上可达；不能据此宣称 de-novo communication origin。

## 连续 Subject VM 生命周期修复

C8c 前置暴露出一个通用连续运行 bug：当某 tick 没有实际 emitted ThoughtEvent token 时，runtime 会清空 pending thought token，却错误保留 pending recall metadata；由于没有 token，不会生成 objective snapshot/commit，下一 tick 因此误报上一轮 activation metadata 未提交。

修复使 recall metadata 与 emitted token 生命周期一致：无 emitted token 时不存在待提交 recall metadata。该修复有独立连续两 tick 回归测试，不是 C8 专用 discard 或异常绕过。

## C8c：short ecological exposure

正式 C8c 使用新 seed `15541～15546`、256 founder、64 tick，并保留 turnover 物理噪声：`channel_loss=0.15`、`receiver_noise=0.1`、`source_noise=0.03`、`max_signal_delay=3`。legacy optional cognition 被移出 optional action routing，使 Subject VM 保持唯一 optional routing owner；环境资源、mortality、functional modules 与 physiology 不按通信结果调参。

6/6 source 均出现自然采样的 SIGNAL、实际 direct reception、signal/target projection 物理结算、出生与完整通信结构继承；final alive 为 `351～372`。状态：`qualified-c8c-role-free-short-ecological-exposure`。

C8c 只资格化“role-free standing variation 在真实 birth/death world 中确实被调用和传递”，**没有 communication/no-communication 对照，也不评价通信有利、fitness 或选择方向**。

## C8d：user-local long-horizon lineage-frequency audit

C8d 的冻结 target 未改动。用户本地正式结果覆盖 seed `15551～15556`，每 source 从同一个 256-founder bootstrap checkpoint 分叉为 `intact-role-free` 与 `transport-cut-equal-sender-cost`，1920 tick，checkpoint `480/960/1440/1920`；canonical status 为 12/12 complete、missing/invalid 均为空。当前基线重新计算 target registry 仍为 `597ac50f4fca32915efc9409c34a4bce618827672d364a725528d1e73e950573`，并对上传 `study_report.json` 离线重算 assessment；重算结果与上传 `assessment.json` 字节完全一致，assessment identity 为 `bd4a7f1e0e52113d1564578ecd33c16a93f015ec9043f05c7acc6027dfc0e669`。

transport cut 只切断 direct delivery：SIGNAL action sampling、target projection、carrier projection、base signal cost 与 projection physical cost 均先正常结算，再清空新 pending direct messages；不改变 random stream。

主要响应预注册为全部 founder lineage 的 paired frequency total variation，而不是观察结果后挑选“表现好的通信表型”。三个结构轴只做描述，不参与 pass/fail。至少 4/6 source 必须在 final 出现非零 lineage-TV，且至少 4/6 source 在两个以上 checkpoint 重复非零；没有 effect-size floor。

正式 assessment 为 `qualified-c8d-role-free-transport-mediated-lineage-frequency-response`：6/6 source 的 final lineage-TV 非零，6/6 source 在至少两个 checkpoint 重复非零。允许的结论仍只到 **role-free transport-mediated lineage-frequency response**。这说明在冻结 turnover world 与 delivery-only transport cut 下，message transport 与 paired founder-lineage demographic response 存在因果联系；不授权 natural selection、fitness advantage、de-novo communication origin、language evolution，也不授权从三个描述性 structural axes 中事后挑选“被选择”的表型。

下一阶段冻结为独立新 source 的 C8d replication；原 `15551～15556` 不参与复制 pass/fail。只有独立复制满足预注册合同后，才允许另行讨论是否升级 natural-selection 措辞。

正式长程面板必须用户本地运行。`studies/d1z_subject_vm_communication_c8d_role_free_lineage_frequency_v1/LOCAL_RUN_COMMANDS.md` 已包含 target 校验、可选 smoke、source 准备、12 branch 运行、status、assemble、assessment 与 `pack-final`；通常只需上传最终 canonical ZIP。
