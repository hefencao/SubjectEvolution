# POST-v0.193：Promotion 补丁与探索历史绑定

## 问题

单个 promotion patch 只能表达 baseline tree 到 accepted tree 的差异，不能保存原探索分支的 commit graph、原 SHA、branch ref、作者和提交消息。即使另行交付 exploration snapshot，若两者没有 manifest 和 checksum 绑定，patch 仍可能被误当成完整历史。

## 决策

新增 `se-promotion-handoff pack/verify/restore`。完整 promotion 交接必须包含：

- promotion patch；
- promotion Git bundle；
- 原 exploration snapshot；
- selected exploration commits；
- promotion commits；
- promotion mode 与 tree relation；
- 全部载荷 checksum。

## 机器验证

verifier 从 promotion bundle 中 checkout baseline，实际应用 patch，并要求 `git write-tree` 等于 manifest 中的 promotion tree；同时验证嵌套 exploration snapshot 的身份和 selected commit 顺序。restore 命令可同时恢复正式 promotion 历史和原探索历史。

## 边界

- patch 仍是必要的 tree migration artifact，但不是 history transport；
- exploration snapshot 保存探索历史，但不保存正式 promotion commit；
- promotion bundle 保存正式 commit，但不替代原探索 snapshot；
- 只有 promotion handoff 将三者绑定后，才是完整晋升交接。

本轮只修改工作流与交接工具，不改变 Subject VM 科学状态，也不升级项目版本。
