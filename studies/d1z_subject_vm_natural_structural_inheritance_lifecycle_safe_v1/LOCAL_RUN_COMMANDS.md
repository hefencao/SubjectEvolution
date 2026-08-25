# Local run

先验证冻结 target，再运行完整 paired panel。结果根目录必须在项目树外：

```bash
PYTHONPATH=src python studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/run_panel.py \
  --target studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/target.json \
  --output-root <project-external-result-root> \
  --max-workers 1
```

该 panel 的 lifecycle-safe capacity 只是通用执行合同；结果不能用于 fitness、
lifecycle selection 或催化筛选资格。
