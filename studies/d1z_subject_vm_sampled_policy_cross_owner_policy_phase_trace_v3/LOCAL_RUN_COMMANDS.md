# Frozen local commands after preregistration commit

Formal runner is single-use. The output root, runner log directory, controller PID/RC sentinels, and controller stdout/stderr files must all be absent before launch.

The scientific runner CLI below is unchanged from V2 except for the fresh V3 target/root/log identity. The outer controller transport is operational-only and MUST fully detach its file descriptors at the `setsid` invocation.

```bash
PID=/tmp/subjectevolution_v0369_bounded_action_trace_v3_controller.pid
RC=/tmp/subjectevolution_v0369_bounded_action_trace_v3_controller.rc
OUT=/tmp/subjectevolution_v0369_bounded_action_trace_v3_controller.stdout.log
ERR=/tmp/subjectevolution_v0369_bounded_action_trace_v3_controller.stderr.log

setsid -f bash -lc '
  cd /home/unkloser/projects/SubjectEvolution
  source ~/anaconda3/etc/profile.d/conda.sh
  conda activate se
  echo $$ > /tmp/subjectevolution_v0369_bounded_action_trace_v3_controller.pid
  python studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/run_panel.py \
    --target studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/target.json \
    --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3 \
    --log-dir /tmp/subjectevolution_v0369_bounded_action_trace_v3_execution \
    --max-workers 16
  rc=$?
  echo "$rc" > /tmp/subjectevolution_v0369_bounded_action_trace_v3_controller.rc
  exit "$rc"
' </dev/null >"$OUT" 2>"$ERR"
```

The launcher must return immediately. Subsequent polling must use independent short commands only; do not use a session-observer call that owns the controller lifecycle.

Only after controller RC=0 and mechanical completeness is exactly 16 final worlds / 0 partial worlds / 16 observation reports / 16 world manifests with all child stderr empty, invoke the assessor exactly once:

```bash
python studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3
```

No resume, rerun, seed substitution, target edit, horizon extension, or reassessment is authorized after formal execution begins.
