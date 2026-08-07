# Git 历史恢复载荷

当前线性历史默认使用 **Exact Patch Replay v1**，不再以旧 `promotion handoff v2` 的 `update-ref` / synthetic reflog 作为默认恢复方式。

`communication_c5_exact_patch_replay_v1/` 用于从 C4b 正式 baseline `69384ef2...` 重演 C5：

- `main-exp/communication-c5-ecological-bridge`：历史 HOLD design branch，保留，不单独 merge；
- `main-exp/communication-c5-result-replication`：四提交 exploration；
- `promote/communication-c5-result-replication`：四提交正式 promotion；
- promotion 的首提交已经正式接受 C5 design，因此不需要操作员再判断 design 是否应进 main。

恢复脚本使用正常 `git switch -c`、`git am -k --3way` 和 `git merge --ff-only`，逐提交检查原 SHA/tree，并要求正常 `am:` branch reflog。失败时不删除已经生成的分支。

分支删除遵守仓库硬规则：只有单提交且该同一 commit 已经进入 main 的分支才允许删除；多提交、未合并、HOLD/ARCHIVE、或仅被不同 SHA promotion 重做的分支不得删除。
