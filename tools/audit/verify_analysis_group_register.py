import csv, json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
with (root / "catalog/analysis_group_register.csv").open(encoding="utf-8-sig", newline="") as f:
    register = list(csv.DictReader(f))
with (root / "catalog/analysis_group_file_links.csv").open(encoding="utf-8-sig", newline="") as f:
    links = list(csv.DictReader(f))
assert register, "No analysis groups registered"
group_ids = {r["group_id"] for r in register}
assert len(group_ids) == len(register), "Duplicate group_id"
assert all(r["group_id"] in group_ids for r in links), "Link references unknown group"
required = ["files", "entity", "available_data", "completed_analysis", "gaps", "next_step"]
assert all(all(r.get(k, "").strip() for k in required) for r in register), "Incomplete analysis chain"
assert all(r.get("file_role", "").strip() and r.get("product_class", "").strip() and r.get("relationship_status", "").strip() for r in links), "Incomplete file-link classification"
keys = [(r["group_id"], r["file_path"]) for r in links]
assert len(keys) == len(set(keys)), "Duplicate group/file link"
missing_expected = []
missing_unexpected = []
for r in links:
    path = root / r["file_path"]
    if r["relationship_status"] == "expected_output_missing":
        if path.exists():
            missing_unexpected.append(r["file_path"])
        else:
            missing_expected.append(r["file_path"])
    elif not path.exists():
        missing_unexpected.append(r["file_path"])
assert not missing_unexpected, f"Unexpected missing paths: {missing_unexpected}"
print(json.dumps({
    "groups": len(register), "file_links": len(links),
    "all_required_chain_fields_filled": True, "all_file_links_classified": True,
    "all_existing_paths_resolved": True, "expected_missing_intermediates": len(missing_expected),
    "statuses": {r["group_id"]: r["record_status"] for r in register}
}, ensure_ascii=False))
