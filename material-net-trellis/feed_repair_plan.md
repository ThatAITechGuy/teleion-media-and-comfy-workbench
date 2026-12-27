# Dec 25 Intel Feed Broken Links Diagnosis & Verified Repair Plan

**Audit Source:** [feed-audit.json](file:///Users/taylor/projects/teleion-research/portfolio/private/data/feed-audit.json) (`revision: d971ef863419e5a36104d04c12f9ca68abe06f2e`, declared `2026-12-25T22:54:42Z`)  
**Repair & Verification Script:** [repair_feed_links.py](file:///Users/taylor/projects/teleion-research/runs/material-net/repair_feed_links.py)  
**Generated Patch Artifacts (Non-Destructive):**
- [feed_missing_indices_patch.jsonl](file:///Users/taylor/projects/teleion-research/runs/material-net/feed-patch/feed_missing_indices_patch.jsonl) (2 schema-matched index item records)
- [feed_missing_indices_edges.jsonl](file:///Users/taylor/projects/teleion-research/runs/material-net/feed-patch/feed_missing_indices_edges.jsonl) (1 parent edge `ohh:index:pipelines --part_of--> ohh:catalog:overview`)
- [feed_repair_verification.json](file:///Users/taylor/projects/teleion-research/runs/material-net/feed-patch/feed_repair_verification.json) (exact before/after dry-run verification)

---

## 1. Root Cause Diagnosis

Across the `14` feed shards (`27,834` items) and `24,764` graph edges (`graph/connections.jsonl`, identical to inline `connections`):

| Edge Category | Count | Share of All Edges | Notes |
|---|---:|---:|---|
| Resolved local item IDs | `20,301` | 81.98% | Both `from` and `to` exist in the 27,834 feed items (`0` missing sources, `0` self-links). |
| External HTTPS URL targets | `3,029` | 12.23% | `108` distinct URLs (`2,482` match an item `link` field and could optionally be canonicalized to item IDs). |
| **Unresolved external IDs** | **`1,434`** | **5.79%** | **`270` distinct missing IDs — broken internal cross-references.** |

### The Exact 2 Missing Index IDs (Causing 1,131 of 1,434 Broken ID Links = 78.87%)

1. **`infhub:cca-bibliography-index` — `793` broken `belongs_to` edges**
   - **Affected items:** `793` `infhub:*` official documentation bits (e.g., `infhub:instructor-structured-outputs`, `infhub:llamaindex-*`, `infhub:cdc-*`) emitted from `Amarel-Taylor-Scott/common-capability-actions`.
   - **Root cause:** The exporter emitted child documentation entries with `{"to": "infhub:cca-bibliography-index", "kind": "belongs_to"}` referencing the bibliography master record (`sources/sources.bib.json`, containing `2,365` verified sources under schema `common-capability-actions.sources.v1`), but omitted the parent `infhub:cca-bibliography-index` `kind: "list"` item from the Dec 25 feed shards.

2. **`ohh:index:pipelines` — `338` broken edges (`337` `belongs_to` + `1` `about`)**
   - **Affected items:** `337` `ohh:pipelines-*` YAML specification bits plus `1` open agent task (`todo:ohh:index-top-pipelines-and-knowledge-packs`, relation `about`).
   - **Root cause:** All sibling Open Harness Hub catalog index records **were** included in the Dec 25 feed (`ohh:catalog:overview`, `ohh:index:adapters`, `ohh:index:logic-packs`, `ohh:index:patterns`, `ohh:index:tools`), all linking `part_of -> ohh:catalog:overview`. Only **`ohh:index:pipelines`** (representing `420` counted YAML specs across `285` domain subdirectories in `Amarel-Taylor-Scott/open-harness-hub/tree/main/catalog/pipelines`) was dropped during feed generation.

---

## 2. Verified Dry-Run Repair Results

Running `python3 runs/material-net/repair_feed_links.py --write-patch runs/material-net/feed-patch`:

| Metric | Before Patch | After Patch (2 Index Records Added) | Delta |
|---|---:|---:|---:|
| Total feed items | `27,834` | `27,836` | `+2` |
| Total graph edges | `24,764` | `24,765` | `+1` (`ohh:index:pipelines -> ohh:catalog:overview`) |
| Resolved local edges | `20,301` | `21,433` | **`+1,132`** |
| **Unresolved external-ID edges** | **`1,434`** | **`303`** | **`-1,131` (-78.87%)** |
| Distinct missing IDs | `270` | `268` | `-2` |
| `infhub:*` broken edges | `793` | **`0`** | `-793` (100% resolved) |
| `ohh:*` broken edges | `338` | **`0`** | `-338` (100% resolved) |

---

## 3. Breakdown & Remediation Plan for Remaining 303 Unresolved IDs

| Prefix | Remaining Broken Edges | Distinct Missing IDs | Examples | Recommended Remediation |
|---|---:|---:|---|---|
| `ietf` | `262` | `252` | `ietf:rfc6402` (3), `ietf:rfc7489` (3), `ietf:rfc882`/`883`/`973` (2 each) | Expected historical obsoleted RFC targets (`newer_than` edges pointing to older RFCs not ingested into the feed). Keep as external RFC stubs or resolve `to` to canonical `https://www.rfc-editor.org/rfc/rfcNNNN` URLs if strict local closure is required. |
| `indie-code` | `33` | `11` | `indie-code:algoreel:algoreel-record` (4), `mathreel-record` (4), `physicsreel-record` (4), `quizreel-record` (4), `statreel-record` (4), `datareel-record` (3), `web-animation:{compose-clip,record-scene}` (3 each) | Add missing `*-record` and `web-animation` module entries in the `indie-code` exporter (or verify whether those modules were renamed/removed in `algoreel`/`mathreel`/`physicsreel`/`quizreel`/`statreel`/`datareel`). |
| `saas` | `6` | `3` | `saas:wave` (2), `saas:housecall-pro` (2), `saas:janeapp` (2) | Add the 3 referenced SMB SaaS comparison records (Wave, Housecall Pro, Jane App) or prune dangling `alternative_to` pointers. |
| `osssaas` | `1` | `1` | `osssaas:supabase` (1) | Remap to existing Supabase item ID in feed or ingest `osssaas:supabase`. |
| `searchdir` | `1` | `1` | `searchdir:cli:4-quadrant-query-planner` (1) | Verify target ID in `searchdir` exporter and emit or fix typo. |

### Deployment Steps (Upstream Feed Repo)
1. Append the 2 validated JSONL lines in `runs/material-net/feed-patch/feed_missing_indices_patch.jsonl` to `graph/part-14.jsonl` (or regenerate via the upstream flagship feed exporter with `infhub:cca-bibliography-index` and `ohh:index:pipelines` enabled).
2. Append the 1 edge line in `feed_missing_indices_edges.jsonl` to `graph/connections.jsonl`.
3. Recompute shard SHA-256 digests in the feed manifest and re-run `feed-audit` to confirm `external_id` drops from `1,434` → `303` (`infhub: 0`, `ohh: 0`).
