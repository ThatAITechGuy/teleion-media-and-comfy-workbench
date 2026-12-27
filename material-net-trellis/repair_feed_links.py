#!/usr/bin/env python3
"""Verify and repair the 2 missing index IDs causing 1,131 of 1,434 broken external-ID
links in the Dec 25, 2026 Intel feed snapshot (portfolio/private/data/feed-*.jsonl).

By default runs in --dry-run mode (read-only verification, zero mutations).
Pass --write-patch <dir> to emit a standalone patch JSONL + repaired verification report
without mutating the upstream snapshot files.
"""
from __future__ import annotations
import argparse, glob, json
from collections import Counter
from pathlib import Path

DATA_DIR = Path("/Users/taylor/projects/teleion-research/portfolio/private/data")


def build_missing_index_records(data_dir: Path) -> list[dict]:
    """Build schema-matched records for the 2 missing index IDs from verified repo trees/sources."""
    # Count exact OHH pipeline specs from tree-open-harness-hub.json
    tree_ohh = json.loads((data_dir / "tree-open-harness-hub.json").read_text())
    entries = tree_ohh.get("tree", tree_ohh)
    pipe_yamls = [
        e["path"]
        for e in entries
        if e.get("type") == "blob"
        and e["path"].startswith("catalog/pipelines/")
        and e["path"].endswith((".yaml", ".yml"))
    ]
    pipe_dirs = [
        e["path"]
        for e in entries
        if e.get("type") == "tree" and e["path"].startswith("catalog/pipelines/")
    ]

    # Count exact CCA bibliography entries from cca-sources.json
    cca_sources = json.loads((data_dir / "cca-sources.json").read_text())
    cca_count = len(cca_sources.get("sources", []))

    return [
        {
            "id": "infhub:cca-bibliography-index",
            "title": f"Common Capability Actions Bibliography Index ({cca_count} verified sources)",
            "text": (
                f"Bibliography source index sources/sources.bib.json in "
                f"Amarel-Taylor-Scott/common-capability-actions catalogs {cca_count} "
                f"primary official documentation and reference sources "
                f"(793 individually indexed as infhub:* bits in the Dec 25 feed). "
                f"Provides canonical attribution, schema version "
                f"({cca_sources.get('schema', 'common-capability-actions.sources.v1')}), "
                f"and domain coverage across developer frameworks, public health, "
                f"standards, and operational documentation."
            ),
            "link": "https://github.com/Amarel-Taylor-Scott/common-capability-actions/blob/main/sources/sources.bib.json",
            "kind": "list",
            "topic": "common capability actions bibliography",
            "level": 95,
            "at": "2026-12-25",
            "by": "flagship-systems",
            "short": f"Index of {cca_count} authoritative bibliography sources backing 793 infhub:* documentation bits.",
            "categories": ["documentation", "reference", "research_and_science"],
            "labels": ["common-capability-actions", "bibliography", "catalog-index"],
            "other_names": ["CCA bibliography index", "infhub bibliography"],
            "asked_as": [
                "Where is the master bibliography index for common-capability-actions?",
                "Which index groups the 793 infhub official documentation references?"
            ],
            "attributes": {
                "repository": "Amarel-Taylor-Scott/common-capability-actions",
                "source_file": "sources/sources.bib.json",
                "schema": cca_sources.get("schema", "common-capability-actions.sources.v1"),
                "source_count": cca_count,
                "indexed_infhub_bits": 793,
                "free": True,
                "lives": "link",
            },
            "connections": [],
        },
        {
            "id": "ohh:index:pipelines",
            "title": f"Open Harness Hub Pipelines Catalog ({len(pipe_yamls)} YAML specs)",
            "text": (
                f"Catalog directory catalog/pipelines in Amarel-Taylor-Scott/open-harness-hub "
                f"holds {len(pipe_yamls)} counted YAML pipeline specifications across "
                f"{len(pipe_dirs)} domain subdirectories (337 individually indexed as bits, "
                f"plus 1 open to-do bit). Covers multi-stage agent review, compliance routing, "
                f"fraud screening, permit verification, and domain operational workflows with "
                f"standardized YAML metadata."
            ),
            "link": "https://github.com/Amarel-Taylor-Scott/open-harness-hub/tree/main/catalog/pipelines",
            "kind": "list",
            "topic": "open harness hub pipelines",
            "level": 95,
            "at": "2026-12-25",
            "by": "flagship-systems",
            "short": f"Index of {len(pipe_yamls)} reusable multi-stage pipeline YAML specs inside Open Harness Hub.",
            "categories": ["development", "research_and_science"],
            "labels": ["open-harness-hub", "pipelines", "catalog-index"],
            "other_names": ["OHH pipelines"],
            "asked_as": [
                "list of open source AI agent pipelines in Open Harness Hub",
                "where are the pipeline YAML specs in Open Harness Hub"
            ],
            "attributes": {
                "repository": "Amarel-Taylor-Scott/open-harness-hub",
                "component_type": "pipelines",
                "component_count": len(pipe_yamls),
                "domain_subdirectories": len(pipe_dirs),
                "indexed_count": 337,
                "free": True,
                "lives": "link",
            },
            "connections": [
                {
                    "to": "ohh:catalog:overview",
                    "kind": "part_of",
                    "strength": 95,
                    "why": "pipelines sub-catalog of Open Harness Hub.",
                }
            ],
        },
    ]


def evaluate(data_dir: Path, extra_records: list[dict]) -> dict:
    item_files = [data_dir / "feed-items.jsonl"] + [
        Path(p) for p in sorted(glob.glob(str(data_dir / "feed-part-*.jsonl")))
    ]
    base_ids: set[str] = set()
    for fp in item_files:
        with fp.open() as f:
            for line in f:
                if line.strip():
                    obj = json.loads(line)
                    if obj.get("id"):
                        base_ids.add(obj["id"])

    patched_ids = set(base_ids) | {r["id"] for r in extra_records}

    def scan_edges(valid_ids: set[str], extra_edges: list[dict]) -> dict:
        total = resolved = ext_url = ext_id = 0
        missing_id_counts: Counter[str] = Counter()
        missing_prefix: Counter[str] = Counter()
        with (data_dir / "feed-connections.jsonl").open() as f:
            for line in f:
                if not line.strip():
                    continue
                e = json.loads(line)
                total += 1
                dst = e["to"]
                if dst in valid_ids:
                    resolved += 1
                elif isinstance(dst, str) and dst.startswith(("http://", "https://")):
                    ext_url += 1
                else:
                    ext_id += 1
                    missing_id_counts[dst] += 1
                    pfx = dst.split(":")[0] if isinstance(dst, str) and ":" in dst else "(none)"
                    missing_prefix[pfx] += 1
        for e in extra_edges:
            total += 1
            if e["to"] in valid_ids:
                resolved += 1
            else:
                ext_id += 1
                missing_id_counts[e["to"]] += 1
        return {
            "total_edges": total,
            "resolved_local": resolved,
            "external_url": ext_url,
            "unresolved_external_id": ext_id,
            "distinct_unresolved_ids": len(missing_id_counts),
            "unresolved_by_prefix": dict(missing_prefix.most_common()),
            "top_unresolved": missing_id_counts.most_common(10),
        }

    new_edges = []
    for r in extra_records:
        for c in r.get("connections", []):
            new_edges.append({"from": r["id"], **c})

    before = scan_edges(base_ids, [])
    after = scan_edges(patched_ids, new_edges)
    fixed = before["unresolved_external_id"] - after["unresolved_external_id"]
    return {
        "base_item_count": len(base_ids),
        "added_index_records": [r["id"] for r in extra_records],
        "patched_item_count": len(patched_ids),
        "before": before,
        "after": after,
        "external_id_edges_repaired": fixed,
        "repair_pct_of_external_ids": round(100.0 * fixed / before["unresolved_external_id"], 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    ap.add_argument("--write-patch", type=Path, default=None, help="Directory to write patch JSONL and verification JSON")
    args = ap.parse_args()

    records = build_missing_index_records(args.data_dir)
    report = evaluate(args.data_dir, records)
    print(json.dumps(report, indent=2))

    if args.write_patch:
        args.write_patch.mkdir(parents=True, exist_ok=True)
        patch_jsonl = args.write_patch / "feed_missing_indices_patch.jsonl"
        with patch_jsonl.open("w") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        edges_jsonl = args.write_patch / "feed_missing_indices_edges.jsonl"
        with edges_jsonl.open("w") as f:
            for r in records:
                for c in r.get("connections", []):
                    f.write(json.dumps({"from": r["id"], **c}, ensure_ascii=False) + "\n")
        ver_json = args.write_patch / "feed_repair_verification.json"
        ver_json.write_text(json.dumps(report, indent=2) + "\n")
        print(f"Wrote patch files to {args.write_patch}")


if __name__ == "__main__":
    main()
