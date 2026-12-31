"""Supplement the packaged Center Audit 2.5.1 JSON schema with semantic receipt checks.
This does not validate the full schema or establish truth of the evidence.
"""
import json
import re
import sys
from pathlib import Path


def check(data):
    errors = []
    if not isinstance(data, dict):
        return ["receipt must be an object"]
    required = ("schema_version", "result", "case_file", "fusion", "evidence",
                "trajectory", "confirmed_defects", "disproven_concerns", "unknowns", "repair_contract")
    missing = [k for k in required if k not in data]
    if missing:
        return ["missing " + ", ".join(missing)]
    if data["schema_version"] != "2.5.1":
        errors.append("use the packaged QUADRA Center Audit 2.5.1 dialect")
    if any(not isinstance(data[k], dict) for k in ("case_file", "fusion", "trajectory", "repair_contract")) or any(not isinstance(data[k], list) for k in ("evidence", "confirmed_defects", "disproven_concerns", "unknowns")):
        return errors + ["receipt container types invalid"]
    ids = set()
    for row in data["evidence"]:
        eid = row.get("id") if isinstance(row, dict) else None
        if not isinstance(eid, str) or not re.fullmatch(r"E[1-9][0-9]*", eid) or eid in ids:
            errors.append(f"invalid or duplicate evidence id: {eid}")
        else:
            ids.add(eid)

    def refs(obj, path=""):
        if isinstance(obj, dict):
            for key, value in obj.items():
                p = path + "." + key
                if key == "evidence_ids" or key.endswith("_evidence_ids"):
                    if not isinstance(value, list) or any(not isinstance(x, str) or x not in ids for x in value):
                        errors.append(f"invalid or dangling evidence reference: {p}")
                else:
                    refs(value, p)
        elif isinstance(obj, list):
            for i, value in enumerate(obj):
                refs(value, f"{path}[{i}]")

    refs(data)
    verdict = data["result"]
    confirmed = data["confirmed_defects"]
    falsifier = data["case_file"].get("falsifier")
    if verdict not in ("DEFECT_CONFIRMED", "NO_DEFECT_CONFIRMED", "INCONCLUSIVE"):
        errors.append("unknown verdict")
    if verdict in ("DEFECT_CONFIRMED", "INCONCLUSIVE") and not (isinstance(falsifier, str) and falsifier.strip()):
        errors.append("qualified falsifier required")
    if verdict == "DEFECT_CONFIRMED":
        if not confirmed:
            errors.append("confirmed verdict requires at least one defect")
        for row in confirmed:
            if not isinstance(row, dict) or not row.get("evidence_ids") or not row.get("root_cause"):
                errors.append("confirmed defect requires referenced evidence and causal claim")
    elif confirmed:
        errors.append("nonconfirmed verdict cannot contain confirmed defects")
    if verdict == "NO_DEFECT_CONFIRMED":
        disproof = any(isinstance(row, dict) and row.get("evidence_ids") and row.get("evidence_of_absence") for row in data["disproven_concerns"])
        observed = any(isinstance(row, dict) and row.get("relation") in ("ABSENCE", "CONTRADICTS") and row.get("result") for row in data["evidence"])
        if not (disproof or observed):
            errors.append("no-defect verdict needs actual bounded disproof evidence, not only a proposed falsifier")
    if verdict == "INCONCLUSIVE" and not (data["unknowns"] or data.get("safety_stops")):
        errors.append("inconclusive verdict must identify missing evidence or safety stop")
    if verdict != "DEFECT_CONFIRMED" and data["repair_contract"].get("applicable") is True:
        errors.append("repair contract cannot claim applicability for a nonconfirmed verdict")
    t = data["trajectory"]
    links = t.get("links")
    unproven = t.get("unproven_links")
    if not isinstance(links, list) or not isinstance(unproven, list):
        errors.append("trajectory lists required")
    elif data["fusion"].get("likelihood") == "CERTAIN" and (unproven or any(not isinstance(row, dict) or row.get("proven") is not True for row in links)):
        errors.append("CERTAIN cannot rely on an unproven trajectory; separate unrelated uncertainty")
    return errors


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: python validate_receipt.py receipt.json")
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        errors = check(data)
    except (OSError, ValueError, TypeError) as exc:
        errors = [str(exc)]
    print(json.dumps({"semantic_valid": not errors, "errors": errors,
                      "limitation": "not full JSON schema validation or independent proof"}))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
