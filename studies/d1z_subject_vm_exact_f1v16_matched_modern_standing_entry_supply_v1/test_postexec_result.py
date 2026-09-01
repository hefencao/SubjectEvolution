from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/result.json")

def test_v0453_raw_and_summary_are_exact():
    r=json.loads(RAW.read_text()); s=json.loads((HERE/"result_summary.json").read_text())
    assert r["canonical_sha256"]=="541dbbd4cba9bbb6468367059a6f6c4167ad8286525c9b6e1e1a2fab1374a5b3"
    assert hashlib.sha256(RAW.read_bytes()).hexdigest()=="0bcd9ee31e1e99b0e6e78f9fefd431d840b4b40e3ff8f99920d8db4c5110823a"
    assert s["summary_sha256"]=="6f69630d1359842fb2c3cf02621cc0d4212276568d7a7485507deb04155c1f86"
    assert hashlib.sha256((HERE/"result_summary.json").read_bytes()).hexdigest()=="8c3296434f718fad6fa5d88c1f344af7f00eccf56c0ac69b3ba5154c6bfaf787"
    assert s["final_generation_counts"]=={"query_positive":78,"downstream_positive":0,"joint_positive":0}
    assert s["mate_structure_exact_copy_count"]==2048 and s["independent_final_structures"]==2048 and s["fixed_standing_mutation_births"]==6144

def test_v0452_target_source_bytes_remain_exact_at_prereg_commit():
    t=json.loads((HERE/"target.json").read_text())
    assert t["canonical_sha256"]=="b5dc7c9190ce61c097ad3e7d110b0b1a6c3d6c5c46755be90a65e7ce96c4b0d5"
    for item in t["source_identity"]:
        got=subprocess.check_output(["git","show",f"e9460805:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(got).hexdigest()==item["sha256"]
