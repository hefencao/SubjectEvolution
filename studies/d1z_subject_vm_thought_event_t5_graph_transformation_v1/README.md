# ThoughtEvent T5：图中介 parent-child 变换审计

本研究保持 T3/T4 的单一 `latest-prior` selector、统一 ThoughtEvent arena 与真实 parent DAG 不变，将 recalled content 从直接同坐标残差改为固定实验图中的两级处理：`tanh recall node → phase-ordered edge → tanh integrator → child token`。

对照包括 T4 直接回灌基线、graph no-recall、内容坐标置换、routing shuffle 与等成本 zero-content。该研究只资格化固定图中的 parent-child 变换，不授权思维链、分布式认知、multi-head、retention 或语言。
