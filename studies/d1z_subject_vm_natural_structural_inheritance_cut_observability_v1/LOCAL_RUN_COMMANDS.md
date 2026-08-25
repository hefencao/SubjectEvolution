# Local run

结果根目录必须在项目树外：

```bash
PYTHONPATH=src python studies/d1z_subject_vm_natural_structural_inheritance_cut_observability_v1/run_panel.py \
  --target studies/d1z_subject_vm_natural_structural_inheritance_cut_observability_v1/target.json \
  --output-root <project-external-result-root> \
  --max-workers 1
```

这是合同可识别性修正 panel，不是 fitness 或催化筛选 panel。
