# Alignment authority

`docs/alignment/` 保存**跨迭代仍然约束研究方向**的对齐文档。它与 `docs/迭代/` 的职责不同：

- `docs/迭代/`：单轮设计、迁移记录、冻结 target 的 source identity；默认不是后续聊天必须读取的长期方向 owner。
- `docs/alignment/`：为了防止后续工作走偏而必须跨轮保留的方向/阶段边界；是否需要读取由 `state/governance_manifest.json` 的 `alignment_authority` 精确列出。
- 某些旧 `docs/迭代/` 文件已被 frozen target 绑定 SHA，不能为了目录整理事后改名或改内容。因此允许保留**不可变 legacy source + active alignment copy**这一种受控重复；机器状态必须只把 alignment copy 标为 active authority。

active alignment 只保存可跨迭代复用的约束。版本号、单轮假设、实现接线、阶段编号、当前阶段目标、组件标签、seed、panel、target/hash、结果数字、未冻结解释和下一轮方案不得追加到这里；它们分别归 `docs/迭代/`、`docs/results/`、`PROJECT_STATUS` 或 machine registries。稳定阶段边界必须改写成不依赖当前路线的资格规则。

## 晋升规则

当一个迭代文档开始承担“未来若不读就可能走错方向”的职责时，不应继续只留在 `docs/迭代/`：

1. 若未被 frozen target 绑定，可直接迁入本目录并更新引用；
2. 若已被 frozen target 绑定，保留旧文件 byte-exact，并复制到本目录成为 active authority；
3. 在 manifest 的 `alignment_authority` 中登记 `always_read`、`active_read` 或对应 research-line mapping；
4. `se-workspace governance check` 必须验证 active alignment 文件存在、被 Git 跟踪并进入实际 first-read 顺序。
