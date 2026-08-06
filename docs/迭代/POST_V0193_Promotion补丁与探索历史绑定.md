# POST-v0.193：Promotion Handoff v2 原地恢复

## 复现的问题

v1 的 `restore` 实际语义是分别 clone promotion 与 exploration 两个仓库。该行为可以用于隔离审查，但不会在操作员正在工作的仓库中恢复原分支 refs；因此即使两个 clone 含有文件和对象，也不满足“还原当前仓库 exploration/promotion 记录”的需求。

## 决策

v2 将默认恢复改为原地 exact-ref import：

```bash
se-promotion-handoff restore --handoff <handoff.zip> --project .
```

它从两个 bundle 导入对象，并以单次 `git update-ref --stdin` transaction 创建/验证 promotion、exploration 和稳定审计 refs。操作不 checkout、不移动 HEAD、不修改 index/worktree。同名 ref 冲突时在导入前失败，不静默覆盖。

旧 clone 行为更名为 `clone-histories`。

## 工件结构

v2 直接携带 promotion/exploration bundles、嵌套 exploration snapshot、promotion tree patch、两侧线性 format-patch series、自包含 Python/SH/PowerShell restore 脚本和机器可读 import plan。旧 v1 handoff 可通过 `upgrade` 转换。

## patches + Git 命令方案评估

该方案适合审查和在等价 baseline 上重建新历史，但不能单独满足精确恢复：commit SHA、merge topology、签名和部分 Git 对象语义会丢失；baseline/CRLF/mode/submodule/LFS 差异也可能使重放失败。故最终采用混合方案：bundle 负责精确历史，patches 负责审计和非同一历史 fallback，checksum 绑定脚本负责安全执行。

本轮只修改 Git 交接工具与治理，不改变 SG-03 科学状态，不升级项目版本。
