from __future__ import annotations
from dataclasses import asdict, replace
import json
from pathlib import Path
import numpy as np
import pytest
from se.cfg import load_config, validate_config
from se.config_identity import strip_inactive_extensions
from se.env.diversity import COMPOSABLE_ABIOTIC_FIELD_SCHEMA, composable_scalar_field, normalized_grid
from se.env.gpu import DeviceEnvironment
from se.env.world import Environment
from se.runtime.sim import Simulation
ROOT=Path(__file__).resolve().parents[1]; CONFIG=ROOT/'configs/mvp_short_composable_abiotic_environment_v1.json'; LEGACY=ROOT/'configs/mvp_short_d3d_persistent_resource_renewal_longrun.json'
def _grid(c):
 yy,xx=np.mgrid[0:c.world.grid_y,0:c.world.grid_x]; return normalized_grid(xx,yy,grid_x=c.world.grid_x,grid_y=c.world.grid_y,xp=np)
def test_composable_abiotic_config_loads_three_independent_fields():
 c=load_config(CONFIG); validate_config(c); assert c.environment.abiotic_field_schema==COMPOSABLE_ABIOTIC_FIELD_SCHEMA; assert [len(c.environment.terrain_field_components),len(c.environment.signal_openness_field_components),len(c.environment.hazard_field_components)]==[2,2,2]
def test_abiotic_fields_preserve_means_and_move():
 c=load_config(CONFIG); x,y=_grid(c); sig=set()
 for items,b in ((c.environment.terrain_field_components,c.environment.terrain_field_baseline),(c.environment.signal_openness_field_components,c.environment.signal_openness_field_baseline),(c.environment.hazard_field_components,c.environment.hazard_field_baseline)):
  a=composable_scalar_field(items,b,x,y,tick=0,xp=np); z=composable_scalar_field(items,b,x,y,tick=137,xp=np); assert abs(float(a.mean())-b)<2e-14 and abs(float(z.mean())-b)<2e-14; assert not np.array_equal(a,z); sig.add(a.tobytes())
 assert len(sig)==3
def test_cpu_device_fields_match_exactly():
 c=load_config(CONFIG); h=Environment(c); d=DeviceEnvironment(c,backend='cpu')
 from se.env.physiology import physiology_fields
 from se.env.signal_medium import signal_openness_field
 for t in (0,17,73,149):
  h.hazard=h._hazard_pattern(t); h.update_physiology_fields(t); d.hazard=d._hazard_pattern(t); d.oxygen,d.terrain,d.wear=physiology_fields(c,t,xp=np); d.signal_openness=signal_openness_field(c,t,xp=np)
  assert np.array_equal(h.hazard,d.hazard) and np.array_equal(h.terrain,d.terrain) and np.array_equal(h.signal_openness,d.signal_openness)
def test_checkpoint_resume_preserves_abiotic_trajectory(tmp_path):
 c=load_config(CONFIG); a=Simulation(c,tmp_path/'a',backend='cpu'); b=Simulation(c,tmp_path/'b',backend='cpu')
 for _ in range(6): a.step(); b.step()
 cp=b.save_full_checkpoint(tmp_path/'b.sechk'); r=Simulation.from_checkpoint(cp,tmp_path/'r',backend='cpu',until_tick=12)
 for _ in range(6): a.step(); r.step()
 for n in ('hazard','terrain','signal_openness'): assert np.array_equal(getattr(a.environment,n),getattr(r.environment,n))
def test_old_identity_strips_inert_defaults():
 e=strip_inactive_extensions(asdict(load_config(LEGACY)))['environment']
 for k in ('abiotic_field_schema','terrain_field_baseline','terrain_field_components','signal_openness_field_baseline','signal_openness_field_components','hazard_field_baseline','hazard_field_components'): assert k not in e
def test_disabled_rejects_hidden_components():
 c=load_config(CONFIG)
 with pytest.raises(ValueError,match='disabled abiotic compositor'): validate_config(replace(c,environment=replace(c.environment,abiotic_field_schema='disabled')))
def test_budget_rejects_hidden_clipping():
 c=load_config(CONFIG); first=c.environment.hazard_field_components[0]; bad=replace(c,environment=replace(c.environment,hazard_field_components=(replace(first,amplitude=.35),*c.environment.hazard_field_components[1:])))
 with pytest.raises(ValueError,match='baseline boundary margin'): validate_config(bad)
def test_manifest_declares_no_feedback(tmp_path):
 c=load_config(CONFIG); c=replace(c,run=replace(c.run,ticks=2,metrics_period=1,checkpoint_period=2,evolution_evaluation_period=2)); Simulation(c,tmp_path/'run',backend='cpu').run(until_tick=2); m=json.loads((tmp_path/'run/run_manifest.json').read_text())['environment_abiotic_dynamics']; assert m['schema']==COMPOSABLE_ABIOTIC_FIELD_SCHEMA and m['outcome_feedback'] is False and m['formal_environment_plurality_audit_authorized'] is False
def test_decision_mechanism_only():
 from se.experiments.subject_vm_short_paired_study import _canonical_sha256
 d=json.loads((ROOT/'protocols/decisions/environment_composable_spatiotemporal_abiotic_fields_v1.json').read_text()); u=dict(d); h=u.pop('decision_sha256'); assert h==_canonical_sha256(u); assert d['runtime_default_enabled'] is False and d['formal_environment_plurality_audit_authorized'] is False
