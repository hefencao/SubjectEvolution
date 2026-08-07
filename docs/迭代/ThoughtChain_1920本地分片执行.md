# 1920-tick 思维链正式面板：本地分片执行

P1～P3 与独立 P4c 生态因果有效性已经资格，但尚无 1920-tick 正式结果。本轮只建设可复现的本地执行链，不把工具可用性解释为思维链长程有效。

正式面板固定为六个 source、两种 task demand、五个 chain arms，共 60 个 shard。每个 shard 只写自己的目录，每 480 tick 保存一次 full checkpoint 和 canonical `progress.json`；中断后只能从最近正式 checkpoint 继续。`assemble` 要求 60/60 branch records 的 registry/source/branch SHA 全部精确，拒绝部分结果或损坏分片。

P4c assessment 作为已完成前置证据绑定到 v2 registry。1920 面板仍禁止 communication、双 cue、单资源反馈、entity/lineage feedback、结果后替换 seed 或修改 hazard/support/cost。人口、完整性、能量与四资源 requested/harvested 分开报告，不合成 scalar reward。

大型 checkpoint 保留在本地用于续跑；回传默认使用轻量结果包，仅包含 registry、source records、60 branch records、study 与 assessment。收到轻量结果包后才能冻结正式结论并决定是否进入 SignalEvent mapping/communication 扩展。
