# COMM-C8a clean-source 通信可达性审计

C8a 不加入 bootstrap、sender/receiver 角色、communication reward、资源反馈或生态选择，只检查当前 C6/C7 已资格通信结构能否从普通空 Subject Graph 自行出现。

六个新 seed `15501～15506` 一致：初始 expressed node、carrier path、target path 与 action-output path 全部为零；按当前 birth inheritance/mutation 再生成一代后仍全部为零。现有 signal/target mutation 只在已经 expressed 的 node 上修改 port/gate，因此不能从 clean empty graph 创造通信结构。

正式状态：`qualified-c8a-clean-source-communication-reachability-blocked`。

该结果只证明**当前实现的 clean-source 结构可达性被阻塞**，不是“通信在演化上不可能”。下一步只授权 C8b：向所有 founder 施加同一、role-free、与环境结果无关的 standing-variation bootstrap，并单独验证其身份无关性、继承性和有界成本。bootstrap 本身不得称为 evolved communication。

## C8b v1 失败

C8b 首个 standing-variation 构造没有进入生态阶段。64-founder 中用于 target/output 的 rank 公式未覆盖 active/disabled 全部注册状态，同时 assessment 错误假定 carrier 每条 active path 只有 1 cost unit；冻结 C3 carrier cost 实际为 2 units/path。该失败不涉及 sender/receiver role 或生态 outcome，C8b v1 作为设计失败保留，后续只能用不重叠 seed 的 C8b2 修复分布构造和成本读取，不能修改物理成本或资格门。
