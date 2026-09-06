# Runtime-request runner apparatus v2

Development-only apparatus repair. `core.py` is the single shared implementation for future prereg runner and preflight; its callback exactly accepts keyword-only `seed` and `p`. The preflight executes exact F1 on development seed5201 and a two-source ProcessPool on5202/5203 using temporary roots only. No fresh family is touched.
