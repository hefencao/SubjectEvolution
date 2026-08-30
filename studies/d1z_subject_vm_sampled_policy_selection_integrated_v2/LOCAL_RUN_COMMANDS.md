# Detached formal commands — execute only from the clean v0.360 preregistration commit

Result root, runner log directory, controller PID/RC sentinels, and controller logs must all be absent before launch. Do not pre-create the runner log directory.

## Detached runner launch

The launcher itself must return immediately. The detached child writes PID and terminal RC asynchronously.

```bash
setsid -f bash -lc '
  set +e
  echo $$ > /tmp/subjectevolution_v0361_controller.pid
  source ~/anaconda3/etc/profile.d/conda.sh
  conda activate se
  cd /home/unkloser/projects/SubjectEvolution
  python studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/run_panel.py \
    --target studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/target.json \
    --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_integrated_v2 \
    --log-dir /tmp/subjectevolution_v0361_execution \
    --max-workers 16 \
    > /tmp/subjectevolution_v0361_controller.stdout.log \
    2> /tmp/subjectevolution_v0361_controller.stderr.log
  rc=$?
  printf "%s\n" "$rc" > /tmp/subjectevolution_v0361_controller.rc
  exit "$rc"
' </dev/null >/tmp/subjectevolution_v0361_launcher.stdout.log 2>/tmp/subjectevolution_v0361_launcher.stderr.log
```

After launch, do **not** observe or retain the launcher session. Poll only from new short-lived commands by checking the asynchronous PID/RC sentinels and controller log sizes. Do not inspect arm scientific raw while RC is absent.

Only after controller RC exists and mechanical completeness is exactly 32 final arms / 0 partial / 32 observation reports / 32 arm manifests / all child stderr empty may the independent assessor be invoked exactly once:

```bash
python studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_integrated_v2
```

No partial resume, arm rerun, second assessment, seed rescue, horizon extension, pair rescheduling, outcome-adaptive donor/pair replacement, or 149xxx reuse is authorized.
