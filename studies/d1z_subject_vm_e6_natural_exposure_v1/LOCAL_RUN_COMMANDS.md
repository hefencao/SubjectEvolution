# Local run commands

先用 `target.json` 做 source identity 校验，再把每个 seed 写入项目外的全新
output root。输出不回写 Git，也不覆盖 v0.220/v0.240 报告。

```bash
export E6_NATURAL_OUT=/tmp/subject_nn_e6_natural_exposure_v1
mkdir -p "$E6_NATURAL_OUT"

for seed in 91001 91002 91003 91004 91005 91006 91007 91008; do
  PYTHONPATH=src python studies/d1z_subject_vm_e6_natural_exposure_v1/run_probe.py \
    --target studies/d1z_subject_vm_e6_natural_exposure_v1/target.json \
    --output-root "$E6_NATURAL_OUT/seed_$seed" \
    --seed "$seed" \
    --ticks 64
done
```

`seed`、`ticks`、source identity、lifecycle schema 或配置合同不匹配时必须停止；
不得在运行 fresh panel 后调整 seed、horizon 或解释门槛。
