# External benchmark result analysis

Validate external supplementary scores against an exact MovieGenBench
manifest revision. Video CSV rows use zero-based data row numbers because the
published tagged CSV has no explicit ID column; audio JSONL uses its integer
id field serialized as a string. The manifest SHA256 prevents accidental
alignment to a different revision. This utility neither runs official
evaluators nor downloads media.

Example submission.json (replace digest with actual manifest SHA256):

```json
{"manifest_sha256":"REPLACE_WITH_SHA256","configuration":"synthetic-model","results":[{"prompt_id":"0","supplementary_scores":{"quality":0.8}}]}
```

From the repository root:

    sha256sum benchmark/MovieGenVideoBenchWithTag.csv
    python tools/benchmark_analysis/analyze.py benchmark/MovieGenVideoBenchWithTag.csv submission.json --kind video --metric quality
    cd tools/benchmark_analysis
    python -m unittest test_analyze

For audio, supply the appropriate benchmark JSONL and --kind audio.
The result reports missing IDs, coverage and count/mean by concept and
motion level (audio grouped separately). Compare means only for compatible
metrics, identical manifest revisions and matched coverage; this version
does not implement paired comparisons or official scores.

An external cinematic workflow such as
[CineVerse OS](https://github.com/suhasagg/CineVerse-Agentic-Entertainment-OS)
could consume the JSON output through a future importer. No live integration
or benchmark result is claimed. Respect MovieGenBench licensing; do not
redistribute restricted media. AI-assisted code; tests remain unexecuted.
