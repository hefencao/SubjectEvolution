# SG-06A controlled source-health commands

本 study 固定 3 seed × 2 arm、16 lineage × 4 次完整 replacement，`selection_enabled=false`。它只资格化 clean graph 的 generic topology reachability / heredity / bounds / physical cost，不是自然选择实验。

```bash
TARGET="protocols/targets/subject_vm_topology_evolution_sg06a_source_health_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_topology_evolution_sg06a_source_health_v1/final"
mkdir -p "$RESULT_ROOT"

PYTHONPATH=src python -m se.experiments.subject_vm_topology_evolution_sg06a_source_health verify-target --target "$TARGET"
PYTHONPATH=src python -m se.experiments.subject_vm_topology_evolution_sg06a_source_health run --target "$TARGET" --output-root "$RESULT_ROOT" --overwrite
PYTHONPATH=src python -m se.experiments.subject_vm_topology_evolution_sg06a_source_health status --target "$TARGET" --output-root "$RESULT_ROOT"
PYTHONPATH=src python -m se.experiments.subject_vm_topology_evolution_sg06a_source_health pack-results --target "$TARGET" --output-root "$RESULT_ROOT" --output "$(se-workspace path result)/subject_vm_topology_evolution_sg06a_source_health_results.zip"
```
