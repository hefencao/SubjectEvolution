# SG-04 one-proposal multi-history aggregation

该研究只离线重建冻结 SG-04 trace，比较 facts-first 与 proposal-first 两种 normalization placement，并使用 duplicate-primary、zero-contrast-secondary 控制分离候选数量和历史内容。

所有 profile 每个 event 最多输出一个 proposal，并共享一个 event budget。操作成本仅作计数，不是实体能量 debit；不得据此启用 runtime top-2、多头、retention 或永久写入。
