"""Validate and aggregate externally supplied scores, not official benchmark scoring.

Video identifiers are zero-based CSV data row indices tied to the exact manifest
SHA256. Audio identifiers are the published JSONL id fields. No media downloads.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from collections import defaultdict


def load_manifest(path, kind):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    rows = {}
    if kind == "video":
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        if not {"prompt", "concept", "motion_level"} <= set(reader.fieldnames or []):
            raise ValueError("unexpected video manifest headers")
        for i, row in enumerate(reader):
            if not row["prompt"] or not row["concept"] or not row["motion_level"]:
                raise ValueError("incomplete video row")
            rows[str(i)] = (row["concept"], row["motion_level"])
    elif kind == "audio":
        for line in raw.decode("utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if type(row["id"]) is not int:
                raise ValueError("audio ID must be integer")
            key = str(row["id"])
            if key in rows:
                raise ValueError("duplicate audio ID")
            rows[key] = ("audio", "not_applicable")
    else:
        raise ValueError("unknown manifest kind")
    if not rows:
        raise ValueError("empty manifest")
    return digest, rows


def analyze(manifest, digest, submission, metric):
    if submission["manifest_sha256"] != digest:
        raise ValueError("submission manifest revision mismatch")
    configuration = submission["configuration"]
    if not isinstance(configuration, str) or not configuration:
        raise ValueError("configuration required")
    seen, groups = set(), defaultdict(list)
    for row in submission["results"]:
        key = row["prompt_id"]
        if not isinstance(key, str) or key not in manifest or key in seen:
            raise ValueError("unknown or duplicate prompt ID")
        seen.add(key)
        score = row["supplementary_scores"].get(metric)
        if type(score) not in (float, int) or not math.isfinite(score):
            raise ValueError("finite score required for each submitted row")
        concept, motion = manifest[key]
        groups[("all", "all")].append(score)
        groups[("concept", concept)].append(score)
        groups[("motion", motion)].append(score)
    return {"schema_version": 1, "configuration": configuration, "metric": metric,
            "metric_type": "external_supplementary", "manifest_sha256": digest,
            "expected": len(manifest), "submitted": len(seen),
            "missing_ids": sorted(set(manifest) - seen),
            "coverage": len(seen) / len(manifest),
            "groups": [{"dimension": d, "group": g, "count": len(values),
                        "mean": math.fsum(values) / len(values)}
                       for (d, g), values in sorted(groups.items())]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("submission", type=Path)
    p.add_argument("--kind", choices=["audio", "video"], required=True)
    p.add_argument("--metric", required=True)
    args = p.parse_args()
    digest, manifest = load_manifest(args.manifest, args.kind)
    print(json.dumps(analyze(manifest, digest, json.loads(args.submission.read_text()), args.metric), indent=2))
