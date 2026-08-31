# Frozen local commands after v0.398 preregistration commit

Formal runner is single-use. Before launch, the result root, runner log directory, controller PID/RC sentinels, and controller stdout/stderr files must all be absent. Do not create the runner log directory manually.

The scientific runner remains the 32-arm integrated panel with `--max-workers 16`. The outer controller transport is operational-only and must fully detach file descriptors at the `setsid` invocation.

```bash
PID=/tmp/subjectevolution_v0399_integrated_selection_v6_controller.pid
RC=/tmp/subjectevolution_v0399_integrated_selection_v6_controller.rc
OUT=/tmp/subjectevolution_v0399_integrated_selection_v6_controller.stdout.log
ERR=/tmp/subjectevolution_v0399_integrated_selection_v6_controller.stderr.log

setsid -f bash -lc '
  cd /home/unkloser/projects/SubjectEvolution
  source ~/anaconda3/etc/profile.d/conda.sh
  conda activate se
  echo $$ > /tmp/subjectevolution_v0399_integrated_selection_v6_controller.pid
  python studies/d1z_subject_vm_sampled_policy_selection_integrated_v6/run_panel.py \
    --target studies/d1z_subject_vm_sampled_policy_selection_integrated_v6/target.json \
    --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_integrated_v6 \
    --log-dir /tmp/subjectevolution_v0399_integrated_selection_v6_execution \
    --max-workers 16
  rc=$?
  echo "$rc" > /tmp/subjectevolution_v0399_integrated_selection_v6_controller.rc
  exit "$rc"
' </dev/null >"$OUT" 2>"$ERR"
```

The launcher must return immediately. Subsequent polling uses new short-lived commands only; do not attach a session observer to the controller lifecycle. While RC is absent, do not inspect arm science.

Only after controller RC=0 and mechanical completeness is exactly 32 final arms / 0 partial arms / 32 observation reports / 32 arm manifests with all child stderr empty may the independent raw-only assessor be invoked exactly once:

```bash
python studies/d1z_subject_vm_sampled_policy_selection_integrated_v6/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_integrated_v6/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_integrated_v6
```

No partial resume, arm rerun, second assessment, seed substitution, target edit, horizon extension, pair rescheduling, outcome-adaptive donor/pair replacement, or reuse of 323xxx/344xxx/350xxx/355xxx/360xxx/362xxx is authorized after formal execution begins.
