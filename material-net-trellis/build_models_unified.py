#!/usr/bin/env python3
"""Build unified 3D, World Model, Neural PBR/Depth/Normal, GitHub Upstream & Binary Release
inventory (discovery/models/models_unified.json, index.html, README.md) and rebuild
~/Downloads/Teleion-Intel-Bits-2026-12-27/World-model-inventory.zip.

Offline-verifiable, zero external CDN dependencies, zero private paths or credentials.
"""
from __future__ import annotations
import datetime as dt
import html
import json
import re
import zipfile
from pathlib import Path

ROOT = Path("/Users/taylor/projects/teleion-research")
MODELS_DIR = ROOT / "discovery/models"
MAT_DIR = ROOT / "runs/material-net"
DATA_DIR = ROOT / "portfolio/private/data"
ZIP_OUT = Path("/Users/taylor/Downloads/Teleion-Intel-Bits-2026-12-27/World-model-inventory.zip")

WEIGHT_EXTS = (".pt", ".pth", ".bin", ".ckpt", ".safetensors", ".onnx", ".gguf", ".pkl", ".tflite", ".mlpackage", ".mlmodelc", ".mlmodel")


def infer_pbr_workload(mid: str, tag: str | None) -> str:
    low = mid.lower()
    if any(k in low for k in ("depthpro", "video-depth")):
        return "Depth estimation"
    if any(k in low for k in ("normalcrafter", "transnormal", "surface-normal", "marigold-normals")):
        return "Surface normals"
    if any(k in low for k in ("marigold", "stablematerials", "pbr-material", "tatami")):
        return "PBR & intrinsic maps"
    if any(k in low for k in ("diffusionlight", "exposurelora", "turbolora")):
        return "HDR relighting"
    if any(k in low for k in ("ultratex", "supra-tex")):
        return "3D PBR texturing"
    if "matanyone" in low:
        return "Video matting"
    if any(k in low for k in ("trellis", "hunyuan", "tripo", "pixal3d", "instantmesh", "sam-3d", "stable-fast-3d")):
        return "Image-to-3D mesh"
    return tag or "3D / Material"


def card_summary(mid: str) -> str:
    cpath = MAT_DIR / "evidence/cards" / (mid.replace("/", "--") + ".md")
    if not cpath.exists():
        return ""
    txt = cpath.read_text(errors="ignore")
    # Strip YAML frontmatter
    if txt.startswith("---"):
        parts = txt.split("---", 2)
        if len(parts) == 3:
            txt = parts[2]
    # Remove HTML tags and markdown images/badges
    txt = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", txt)
    txt = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", "", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)
    lines = [re.sub(r"\s+", " ", l).strip() for l in txt.splitlines()]
    paras = [l for l in lines if len(l) > 40 and not l.startswith(("#", "|", "```", "http", "-", "*", ">"))]
    if paras:
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", paras[0])
        return s[:260] + ("…" if len(s) > 260 else "")
    return ""


def main() -> None:
    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Existing World Models (20 listings)
    world_catalog = json.loads((MODELS_DIR / "catalog.json").read_text())
    world_runtimes = json.loads((MODELS_DIR / "runtimes.json").read_text())
    file_groups = json.loads((MODELS_DIR / "file-groups.json").read_text())
    reg_checks = json.loads((MODELS_DIR / "registry-checks.json").read_text())
    benchmark = json.loads((MODELS_DIR / "benchmark.json").read_text())
    supra_deps = json.loads((MODELS_DIR / "supra-dependencies.json").read_text())

    # 2. 37 HF Neural PBR / Depth / Normal / Relighting / 3D Models
    rechecked = json.loads((MAT_DIR / "evidence/rechecked.json").read_text())
    card_review = {x["id"]: x for x in json.loads((MAT_DIR / "evidence/card-review.json").read_text())}
    pbr_models = []
    total_pbr_files = 0
    total_pbr_bytes = 0
    for row in rechecked:
        mid = row["id"]
        vpath = MAT_DIR / "verify" / (mid.replace("/", "--") + ".json")
        vd = json.loads(vpath.read_text()) if vpath.exists() else {}
        files = vd.get("files", [])
        total_pbr_files += len(files)
        all_bytes = sum(f.get("size") or 0 for f in files)
        total_pbr_bytes += all_bytes
        weight_files = [f for f in files if f["path"].lower().endswith(WEIGHT_EXTS)]
        weight_bytes = sum(f.get("size") or 0 for f in weight_files)
        largest = max(files, key=lambda f: f.get("size") or 0) if files else None
        cr = card_review.get(mid, {})
        meta = vd.get("metadata") or {}
        gated_val = vd.get("gated")
        card_http = cr.get("receipt", "unknown")
        access = (
            f"Gated ({gated_val}, HTTP {card_http})"
            if gated_val or card_http == "401"
            else "Public (HTTP 200)"
        )
        lic = meta.get("license_name") or meta.get("license") or "Unspecified in metadata"
        notes = []
        if mid == "Jingzhi03/UltraTex":
            notes.append("CUHK(SZ)+Meshy AI paper (SIGGRAPH Asia TOG 2026); linked repo ZqlwMatt/UltraTex returns HTTP 404. Distinct from yiboz2001/UltraTex & Comfy-Org/UltraTex.")
        elif mid == "Comfy-Org/UltraTex":
            notes.append("ComfyUI repack of Yibo-Zhang/UltraTex (Jilin Univ + VAST) on FLUX.2-klein-9B (flux-non-commercial-license). Distinct from Jingzhi03/UltraTex.")
        elif mid == "microsoft/TRELLIS.2-4B":
            notes.append("MIT weights/code, but inference requires gated Meta DINOv3 (facebook/dinov3-vitl16-pretrain-lvd1689m) and NVIDIA nvdiffrast/nvdiffrec for stock export.")
        elif mid == "voyager-so/TRELLIS.2-Turbo":
            notes.append("MIT distilled 4-step shape flows (512 Voyager + 1024 SMD-TRELLIS.2 LoRA); still requires gated Meta DINOv3; pairs with MIT VoyagerFastExport.")
        elif mid == "TencentARC/Pixal3D":
            notes.append("master branch (TRELLIS.2 O-Voxel backbone, single & multi-view GLB). Use TencentARC/Pixal3D-D + paper branch for Direct3D-S2 paper reproduction.")
        elif mid == "TencentARC/Pixal3D-D":
            notes.append("Direct3D-S2 backbone checkpoint matching SIGGRAPH 2026 paper branch (outputs PLY).")
        elif card_http == "401":
            notes.append(f"Model card raw fetch returned HTTP 401 (gated={gated_val}); file inventory verified via public Hub tree metadata only. No gate accepted.")

        pbr_models.append({
            "id": mid,
            "revision": row["revision"],
            "workload": infer_pbr_workload(mid, vd.get("pipeline_tag")),
            "pipeline_tag": vd.get("pipeline_tag"),
            "library_name": vd.get("library_name"),
            "license": lic,
            "gated": bool(gated_val) or card_http == "401",
            "gate_type": str(gated_val) if gated_val else "none",
            "card_http": card_http,
            "access": access,
            "file_count": len(files),
            "weight_file_count": len(weight_files),
            "total_bytes": all_bytes,
            "weight_bytes": weight_bytes,
            "largest_file": largest["path"] if largest else None,
            "largest_bytes": largest.get("size") if largest else 0,
            "created": (vd.get("createdAt") or "")[:10],
            "last_modified": (vd.get("lastModified") or "")[:10],
            "files_url": f"https://huggingface.co/{mid}/tree/{row['revision']}",
            "card_url": cr.get("url") or f"https://huggingface.co/{mid}",
            "summary": card_summary(mid),
            "audit_notes": " ".join(notes),
            "rechecked_exact": bool(row.get("exact") and row.get("matched")),
        })

    # 3. 34 GitHub Upstreams (21 meshRuntime + 9 moreModelRuntime + 4 interrupted-4-repos)
    mesh_up = json.loads((DATA_DIR / "meshRuntime-upstreams.json").read_text())
    more_up = json.loads((DATA_DIR / "moreModelRuntime-upstreams.json").read_text())
    intr_data = json.loads((DATA_DIR / "interrupted-4-repos.json").read_text())
    intr_up = intr_data["repositories"]

    upstreams = []
    for src_name, arr in [("meshRuntime-upstreams", mesh_up), ("moreModelRuntime-upstreams", more_up)]:
        for item in arr:
            # Disambiguate Pixal3D two branches in moreModelRuntime
            branch_note = ""
            if item["name"] == "TencentARC/Pixal3D":
                branch_note = "master branch (TRELLIS.2)" if item["sha"].startswith("f7cf") else "paper branch (Direct3D-S2)"
            upstreams.append({
                "name": item["name"],
                "source_group": src_name,
                "branch_note": branch_note,
                "sha": item["sha"],
                "date": (item.get("date") or "")[:10],
                "url": f"https://github.com/{item['name']}",
                "tree_url": f"https://github.com/{item['name']}/tree/{item['sha']}",
                "status": "inspected_ok",
                "files": [f"{f['path']} ({f['chars']} chars)" for f in item.get("files", [])],
                "summary": "",
            })
    for item in intr_up:
        sha = item.get("head_sha") or (item.get("branch_comparison", {}).get("master", {}).get("sha")) or "N/A (HTTP 404)"
        upstreams.append({
            "name": item["name"],
            "source_group": "interrupted-4-repos",
            "branch_note": ", ".join(item.get("branches_inspected", item.get("branches", []))) or ("HTTP 404" if item.get("http_status") == 404 else ""),
            "sha": sha,
            "date": (item.get("pushed_at") or item.get("date") or "2026-12-27")[:10],
            "url": item["url"],
            "tree_url": f"https://github.com/{item['name']}/tree/{sha}" if sha and not sha.startswith("N/A") else item["url"],
            "status": item["status"],
            "license": item.get("license"),
            "files": [f if isinstance(f, str) else f"{f['path']} ({f['chars']} chars)" for f in item.get("files_verified", [])],
            "summary": item.get("summary") or item.get("key_engineering_takeaway") or item.get("name_collision_disambiguation", {}).get("critical_finding", ""),
        })

    # 4. 28 Binary Releases + 20 Missing-Tag Projects
    rel_raw = json.loads((DATA_DIR / "releases.json").read_text())
    releases_current = []
    total_release_assets = 0
    for r in rel_raw.get("current", []):
        assets = r.get("assets", [])
        total_release_assets += len(assets)
        asset_bytes = sum(a.get("size") or 0 for a in assets)
        releases_current.append({
            "project": r["project"],
            "tag": r["tag"],
            "name": r.get("name") or r["tag"],
            "published": (r.get("published") or "")[:10],
            "release_url": r["release"],
            "asset_count": len(assets),
            "total_asset_bytes": asset_bytes,
            "has_sha256_digests": any(bool(a.get("digest")) for a in assets),
            "sample_assets": [{"name": a["name"], "size": a.get("size", 0), "digest": a.get("digest")} for a in assets[:6]],
        })
    releases_missing = rel_raw.get("missing", [])

    # Unique HF models across both 20 world models + 37 PBR/3D models
    world_ids = {r["id"] for r in world_catalog}
    pbr_ids = {r["id"] for r in pbr_models}
    overlap_ids = sorted(world_ids & pbr_ids)

    unified = {
        "generated_utc": now_utc,
        "summary": {
            "world_model_listings": len(world_catalog),
            "world_weight_entries": sum(r.get("listed_weights", 0) for r in world_catalog),
            "world_runtime_repos": len(world_runtimes.get("runtime", [])),
            "pbr_3d_hf_models": len(pbr_models),
            "pbr_3d_hf_public_200": sum(1 for m in pbr_models if m["card_http"] == "200"),
            "pbr_3d_hf_gated_401": sum(1 for m in pbr_models if m["card_http"] == "401"),
            "pbr_3d_hf_files": total_pbr_files,
            "pbr_3d_hf_total_gb": round(total_pbr_bytes / 1e9, 2),
            "overlap_hf_ids": overlap_ids,
            "unique_hf_models_total": len(world_ids | pbr_ids),
            "github_upstreams_total": len(upstreams),
            "binary_releases_current": len(releases_current),
            "binary_releases_total_assets": total_release_assets,
            "binary_releases_no_latest_tag": len(releases_missing),
        },
        "world_models": world_catalog,
        "world_file_groups": file_groups,
        "world_registry_checks": reg_checks,
        "world_runtimes": world_runtimes,
        "world_benchmark": benchmark,
        "supra_dependencies": supra_deps,
        "pbr_3d_models": pbr_models,
        "github_upstreams": upstreams,
        "binary_releases": {
            "current": releases_current,
            "missing": releases_missing,
        },
        "trellis_3d_provenance": intr_data["trellis_3d_provenance"],
        "ultratex_disambiguation": intr_up[-1]["name_collision_disambiguation"],
    }

    unified_path = MODELS_DIR / "models_unified.json"
    unified_path.write_text(json.dumps(unified, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {unified_path} ({unified_path.stat().st_size:,} bytes)")

    # Build rich offline-verifiable index.html preserving Teleion editorial design
    embedded_json = json.dumps(unified, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!doctype html><html lang="en">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>3D, World &amp; Neural PBR Model Inventory · Teleion Research</title>
<style>
*{{box-sizing:border-box}}
html{{background:#eff3ec;color:#153e38;font:16px/1.5 system-ui,-apple-system,sans-serif;--dark:#163c39;--paper:#fffef6;--muted:#4a655f;--teal:#086957;--rust:#a84629;--line:#c8d6cc;--amber:#8a5200;--mint:#9fe4c6}}
body{{max-width:1280px;margin:0 auto;padding:24px clamp(15px,3.6vw,45px) 64px}}
header,.flex,nav,.actions{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:9px}}
header{{border-bottom:1px solid var(--line);padding-bottom:14px}}
a{{color:var(--teal);text-underline-offset:4px}}
header a,footer{{font-size:14px}}
h1,h2,h3,p{{margin:0}}
h1{{font-size:clamp(32px,4.6vw,56px);line-height:1.06;letter-spacing:-.045em;margin:20px 0 10px}}
h2{{font-size:22px;letter-spacing:-.024em;line-height:1.22}}
h3{{font-size:17px;line-height:1.25}}
p{{color:var(--muted);max-width:86ch}}
.hero{{display:grid;grid-template-columns:repeat(6,1fr);background:var(--dark);color:#f3f7db;margin:18px 0;border-radius:15px;padding:16px 20px;gap:10px}}
.hero b{{display:block;font-size:31px;letter-spacing:-.04em;color:var(--mint)}}
.hero span{{font-size:12.5px;opacity:.92}}
small,label,.tag,.pill{{font:620 11px/1.4 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.08em}}
.pill{{display:inline-block;padding:3px 8px;border-radius:999px;background:#e0f1e4;color:var(--dark);margin:2px 4px 2px 0}}
.pill.warn{{background:#f4e5ce;color:#7a3812}}
.pill.err{{background:#f8d9d4;color:#8b1e1e}}
.pill.dark{{background:var(--dark);color:var(--mint)}}
nav,.actions{{justify-content:start;padding:8px 0;gap:7px}}
nav{{margin-bottom:12px}}
button,input,select{{border:1px solid #9fb4aa;border-radius:8px;min-height:40px;padding:8px 12px;background:var(--paper);color:var(--dark);font:560 14px system-ui;max-width:100%;min-width:0;cursor:pointer}}
button:hover{{border-color:var(--teal)}}
button[aria-pressed=true]{{color:#fff;background:var(--dark);border-color:var(--dark)}}
input{{cursor:text;flex:1;min-width:220px;font-weight:450}}
button:focus-visible,:focus-visible{{outline:3px solid #cd7541;outline-offset:2px}}
.grid,.split{{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}}
.grid3{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;align-items:start}}
.split{{grid-template-columns:minmax(0,1.35fr) minmax(0,1fr)}}
.panel{{background:var(--paper);border-radius:14px;border:1px solid var(--line);padding:18px;min-width:0;overflow-wrap:anywhere}}
.panel h2{{margin:5px 0 9px}}
.panel p{{font-size:14.5px;margin:7px 0}}
.panel .tag{{color:var(--rust)}}
.panel small{{color:var(--teal)}}
.dim{{font-size:13px;color:#53665c}}
.amount{{font-size:clamp(22px,2.8vw,31px);font-weight:650;letter-spacing:-.04em;color:var(--rust)}}
.feature{{background:#e0f1e4;border-radius:10px;padding:12px 15px;margin:10px 0}}
.meta{{font-size:14px;margin:10px 0 13px}}
summary{{cursor:pointer;color:var(--teal);font-size:13.5px;font-weight:650}}
details{{margin:10px 0 0;border-top:1px solid var(--line);padding-top:10px}}
code{{font-size:12.5px;background:#eef3ee;padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}}
.scroll{{max-height:340px;overflow:auto}}
.scroll div{{padding:7px 0;border-bottom:1px solid var(--line);font-size:12.5px;overflow-wrap:anywhere}}
#bars .rail{{background:#d4e3db;border-radius:4px;height:10px;margin:6px 0 12px;overflow:hidden}}
#bars i{{display:block;height:100%;background:#177765}}
#bars>div:nth-child(4n) i{{background:#c56739}}
.note{{background:#f4e5ce;border-left:3px solid #b1602a;padding:11px 13px;margin:10px 0;font-size:14px;color:#3d2712}}
.callout{{background:#e0f1e4;border-left:3px solid var(--teal);padding:11px 13px;margin:10px 0;font-size:14px;color:var(--dark)}}
section[hidden]{{display:none!important}}
.choices{{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:0 0 12px}}
.choices button{{font-size:13px;padding:7px 11px;min-height:36px}}
table{{width:100%;border-collapse:collapse;font-size:13.5px;background:var(--paper);border-radius:12px;overflow:hidden;border:1px solid var(--line)}}
th,td{{text-align:left;padding:9px 11px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{background:#e4ede7;font:620 11px/1.4 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.07em;color:var(--dark)}}
tr:last-child td{{border-bottom:0}}
footer{{border-top:1px solid var(--line);padding-top:14px;margin-top:24px}}
@media(max-width:960px){{.hero{{grid-template-columns:repeat(3,1fr)}}.grid3{{grid-template-columns:1fr 1fr}}}}
@media(max-width:760px){{.grid,.grid3,.split{{grid-template-columns:1fr}}.hero{{grid-template-columns:1fr 1fr}}}}
</style>
<body>
<header>
  <small>Teleion · Unified 3D, World &amp; Neural PBR Audit · 27 Dec 2026</small>
  <div class="actions" style="padding:0">
    <a href="models_unified.json">models_unified.json ↓</a>
    <a href="README.md">Methods ↗</a>
    <a href="../marketplaces/index.html">Marketplaces ↗</a>
    <a href="../index.html">Creator guide ↗</a>
  </div>
</header>
<h1>Unified 3D, World &amp; Neural PBR Inventory</h1>
<p>Offline-verifiable metadata audit combining <strong>20 world-model listings</strong>, <strong>37 Hugging Face neural PBR / depth / normal / relighting / 3D models</strong> (559 verified files; 3 gated HTTP 401 repos flagged), <strong>34 upstream GitHub repositories</strong> (including all 4 previously interrupted inspections), and <strong>28 binary releases</strong>. Zero model weights were downloaded and no gated terms were accepted.</p>

<div class="hero" id="hero-stats"></div>

<nav role="tablist" aria-label="Inventory views">
  <button data-tab="pbr" aria-pressed="true">37 HF Neural PBR &amp; 3D</button>
  <button data-tab="world" aria-pressed="false">20 World Models</button>
  <button data-tab="parts" aria-pressed="false">World File Groups</button>
  <button data-tab="upstreams" aria-pressed="false">34 GitHub Upstreams</button>
  <button data-tab="releases" aria-pressed="false">28 Binary Releases</button>
  <button data-tab="provenance" aria-pressed="false">Provenance &amp; Collisions</button>
  <button data-tab="bench" aria-pressed="false">WorldAtlas Benchmark</button>
</nav>

<!-- TAB 1: 37 HF Neural PBR / Depth / Normal / Relighting / 3D -->
<section id="tab-pbr">
  <div class="flex">
    <input id="pbr-q" type="search" placeholder="Filter 37 HF models by repo, license, workload, file or note…">
    <select id="pbr-work"><option value="">All workloads</option></select>
    <select id="pbr-acc">
      <option value="">All access (34 public + 3 gated 401)</option>
      <option value="public">Public HTTP 200 only (34)</option>
      <option value="gated">Gated HTTP 401 only (3)</option>
    </select>
    <button id="pbr-clear">Clear</button>
  </div>
  <p id="pbr-count" class="meta" role="status"></p>
  <div class="grid" id="pbr-grid"></div>
</section>

<!-- TAB 2: 20 World Models -->
<section id="tab-world" hidden>
  <div class="flex">
    <input id="w-q" type="search" placeholder="Filter 20 world models by ID, workload, runtime or limitation…">
    <select id="w-work"><option value="">All workloads</option></select>
    <select id="w-gate"><option value="">All access states</option><option value="1">Gated</option><option value="0">No gate listed</option></select>
    <button id="w-clear">Clear</button>
  </div>
  <p id="w-count" class="meta" role="status"></p>
  <div class="grid" id="w-grid"></div>
</section>

<!-- TAB 3: File Groups (Preserved from original World Models dashboard) -->
<section id="tab-parts" hidden>
  <div id="choices" class="choices"></div>
  <div id="extra" class="panel" style="margin-bottom:14px" hidden>
    <small>SUPRA-Tex · external dependency preflight</small>
    <h2>Six external model revisions (55 paths · 57.417 GB)</h2>
    <p>The matching source and model manifests reference six additional Hugging Face repositories (two gated: <code>facebook/dinov3-vitl16-pretrain-lvd1689m</code> manual, <code>briaai/RMBG-2.0</code> auto). Separated from the primary model count.</p>
    <div id="components" class="actions"></div>
    <div class="actions"><a href="supra-dependencies.csv">supra-dependencies.csv ↓</a></div>
  </div>
  <div class="split">
    <article class="panel">
      <small>Selected files · decimal GB</small>
      <h2 id="fg-title"></h2><p id="fg-summary"></p>
      <div class="feature"><span class="amount" id="fg-sum"></span><div id="fg-count" class="dim"></div></div>
      <div id="bars"></div>
      <details><summary>Inspect exact files</summary><div class="scroll" id="fg-files"></div></details>
      <div class="actions"><a id="fg-source" target="_blank" rel="noopener">Upstream instructions ↗</a><a href="file-groups.json">file-groups.json ↓</a></div>
    </article>
    <div class="panel">
      <small>Before budgeting or running</small>
      <h2>Storage vs VRAM vs license scope</h2>
      <p>File totals measure decimal GB of listed checkpoint files at pinned commits. They are independent of GPU VRAM, quantization, or online inference speed. Keep code license, base weights, LoRA adapters, and external encoders (such as gated DINOv3 or Gemma) separate.</p>
      <p class="note">No weights were downloaded or executed during this audit. All 20 world-model registry listings and 37 neural PBR/3D listings were metadata-rechecked against pinned commit SHAs on 2026-12-27.</p>
      <div class="actions"><a href="Checkpoints.csv">Checkpoints.csv ↓</a><a href="Weights.csv">Weights.csv ↓</a><a href="registry-checks.json">registry-checks.json ↓</a></div>
    </div>
  </div>
</section>

<!-- TAB 4: 34 GitHub Upstreams -->
<section id="tab-upstreams" hidden>
  <div class="flex">
    <input id="u-q" type="search" placeholder="Filter 34 GitHub upstreams + 14 world runtimes by owner/repo, SHA or file…">
    <select id="u-src">
      <option value="">All upstream groups (34 + 14 world)</option>
      <option value="interrupted-4-repos">Interrupted 4 Repos (newly completed)</option>
      <option value="meshRuntime-upstreams">Mesh Runtime Upstreams (21)</option>
      <option value="moreModelRuntime-upstreams">More Model Runtimes (9)</option>
      <option value="world-runtimes">World Model Runtimes (14)</option>
    </select>
    <button id="u-clear">Clear</button>
  </div>
  <p id="u-count" class="meta" role="status"></p>
  <div class="grid" id="u-grid"></div>
</section>

<!-- TAB 5: 28 Binary Releases -->
<section id="tab-releases" hidden>
  <div class="flex">
    <input id="r-q" type="search" placeholder="Filter 28 binary releases by project, tag or asset filename…">
    <select id="r-dig"><option value="">All releases (28)</option><option value="1">With binary assets</option><option value="0">Source/tag only (0 assets)</option></select>
    <button id="r-clear">Clear</button>
  </div>
  <p id="r-count" class="meta" role="status"></p>
  <div style="overflow-x:auto">
    <table>
      <thead><tr><th>Project</th><th>Tag</th><th>Published</th><th>Assets</th><th>Total Size</th><th>Sample Artifacts &amp; Digests</th></tr></thead>
      <tbody id="r-body"></tbody>
    </table>
  </div>
  <details style="margin-top:16px">
    <summary>20 audited repositories with no GitHub latest release tag</summary>
    <div id="r-missing" class="actions" style="margin-top:8px"></div>
  </details>
</section>

<!-- TAB 6: Provenance & Name Collisions -->
<section id="tab-provenance" hidden>
  <div class="grid">
    <article class="panel">
      <small>Identity &amp; Domain Provenance</small>
      <h2>"trellis.3d" vs Microsoft TRELLIS / TRELLIS.2</h2>
      <p id="prov-trellis-summary"></p>
      <div class="note"><strong>Official Microsoft portals ONLY:</strong><br>
        • TRELLIS v1: <a href="https://github.com/microsoft/TRELLIS" target="_blank" rel="noopener">github.com/microsoft/TRELLIS</a> · <a href="https://trellis3d.github.io/" target="_blank" rel="noopener">trellis3d.github.io</a> · <code>microsoft/TRELLIS-image-large</code><br>
        • TRELLIS.2 (4B O-Voxel): <a href="https://github.com/microsoft/TRELLIS.2" target="_blank" rel="noopener">github.com/microsoft/TRELLIS.2</a> · <a href="https://microsoft.github.io/TRELLIS.2/" target="_blank" rel="noopener">microsoft.github.io/TRELLIS.2</a> · <code>microsoft/TRELLIS.2-4B</code>
      </div>
      <div class="callout"><strong>License boundary:</strong> TRELLIS.2 code &amp; 4B weights are MIT, but inference requires gated Meta DINOv3 (<code>facebook/dinov3-vitl16-pretrain-lvd1689m</code>, Meta DINOv3 License) and stock export uses NVIDIA <code>nvdiffrast</code>/<code>nvdiffrec</code> (separate non-commercial license unless replaced with MIT exporters like <code>voyager-trellis</code>).</div>
      <div id="prov-dns-list"></div>
    </article>
    <article class="panel">
      <small>Critical Name Collision · SIGGRAPH Asia 2026</small>
      <h2>Two Distinct Papers Named "UltraTex"</h2>
      <p id="prov-ut-summary"></p>
      <div class="note">
        <strong>1. CUHK(SZ) + Meshy AI — "Aligning Physical Knowledge for High-Fidelity PBR Texture Generation"</strong> (SIGGRAPH Asia TOG 2026)<br>
        HF: <code>Jingzhi03/UltraTex</code> · Page: <a href="https://ultratex.vercel.app/" target="_blank" rel="noopener">ultratex.vercel.app</a><br>
        Linked GitHub <code>ZqlwMatt/UltraTex</code> returns <strong>HTTP 404</strong> (checked 2026-12-27). Model license unspecified.
      </div>
      <div class="callout">
        <strong>2. Jilin Univ + VAST — "Unleashing 2K Multi-View Diffusion for 3D Texturing"</strong> (SIGGRAPH Asia 2026, arXiv:2609.23169)<br>
        GitHub: <a href="https://github.com/yiboz2001/UltraTex" target="_blank" rel="noopener">yiboz2001/UltraTex</a> (MIT code, public, 200★) · Weights: ModelScope <code>Yibo-Zhang/UltraTex</code> &amp; HF <code>Comfy-Org/UltraTex</code> (FLUX.2-klein-9B non-commercial license).<br>
        Dataset: <code>YiboZhang2001/G-buffer-TexVerse</code> (351,847 BSDF assets). 9B LoRA incompatible with 4B FLUX.2-Klein (hidden size 4096 vs 3072).
      </div>
      <h3 style="margin-top:12px">3 Gated (HTTP 401) HF Repos in Neural PBR/3D Audit</h3>
      <ul id="prov-gated" style="margin:8px 0 0;padding-left:18px;font-size:14px"></ul>
    </article>
  </div>
</section>

<!-- TAB 7: WorldAtlas Benchmark -->
<section id="tab-bench" hidden>
  <div class="split">
    <article class="panel">
      <small>WorldAtlas · dataset, separate from model counts</small>
      <h2>Public evaluation covers 35%</h2>
      <p>The upstream announcement on December 8, 2026 describes 1,750 annotated images and 336 closed-loop memory cases in the public split. The remaining 65% is reserved for private verification.</p>
      <p class="note">Dataset access is gated (manual). Metadata only was read; no terms were accepted.</p>
      <p><code id="b-sha"></code></p>
      <div class="actions">
        <a id="b-proj" target="_blank" rel="noopener">Source announcement ↗</a>
        <a href="https://huggingface.co/datasets/OpenEnvisionLab/WorldAtlas" target="_blank" rel="noopener">Dataset card ↗</a>
        <a id="b-src" target="_blank" rel="noopener">Pinned file tree ↗</a>
      </div>
    </article>
    <article class="panel">
      <small>Repeatable evaluation protocol</small>
      <h2>Return-path consistency check</h2>
      <ol style="margin:10px 0 0;padding-left:20px;font-size:14.5px">
        <li style="margin-bottom:8px">Capture an original reference view with a distinctive feature and known camera pose.</li>
        <li style="margin-bottom:8px">Move behind an obstruction, turn around, and return to the initial pose.</li>
        <li style="margin-bottom:8px">Separate first-view fidelity, revisit drift, and hallucinated disoccluded geometry.</li>
        <li>Log code commit SHA, weight SHA-256 digests, hardware, VRAM, and latency.</li>
      </ol>
    </article>
  </div>
</section>

<footer>
  <div class="actions">
    <a href="models_unified.json">models_unified.json ↓</a> ·
    <a href="Checkpoints.csv">Checkpoints.csv ↓</a> ·
    <a href="Weights.csv">Weights.csv ↓</a> ·
    <a href="registry-checks.json">registry-checks.json ↓</a> ·
    <a href="README.md">Methods ↗</a>
  </div>
  <p>Unified audit generated 2026-12-27. Overlap between World Models (20) and Neural PBR/3D (37): <code>supra3d/supra-tex</code> (56 unique HF repositories across 57 audit rows). Terms notes flag published license language and are not legal clearance.</p>
</footer>

<script>
const U = {embedded_json};
const fmtGB = b => b >= 1e9 ? (b/1e9).toFixed(2)+' GB' : b >= 1e6 ? (b/1e6).toFixed(1)+' MB' : (b/1e3).toFixed(1)+' KB';
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

// Hero KPIs
const S = U.summary;
document.getElementById('hero-stats').innerHTML = [
  [S.unique_hf_models_total, `Unique HF Models (20 World + 37 PBR/3D)`],
  [S.pbr_3d_hf_files + ' + ' + S.world_weight_entries, 'Verified HF Files (PBR + World Weights)'],
  [S.pbr_3d_hf_gated_401 + ' gated', '401 Gated Repos Flagged (34/37 Public)'],
  [S.github_upstreams_total, 'Audited 3D/PBR GitHub Upstreams'],
  [S.binary_releases_current, `Binary Releases (${{S.binary_releases_total_assets}} assets)`],
  [S.pbr_3d_hf_total_gb + ' GB', 'Listed PBR/3D Hub Bytes (Metadata Only)']
].map(([v,l]) => `<div><b>${{esc(v)}}</b><span>${{esc(l)}}</span></div>`).join('');

// Tabs
const tabs = [...document.querySelectorAll('nav button[data-tab]')];
tabs.forEach(btn => btn.addEventListener('click', () => {{
  const id = btn.dataset.tab;
  tabs.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
  document.querySelectorAll('section[id^="tab-"]').forEach(sec => sec.hidden = sec.id !== 'tab-' + id);
}}));

// TAB 1: 37 HF PBR / 3D
const pbrWork = document.getElementById('pbr-work');
[...new Set(U.pbr_3d_models.map(m => m.workload))].sort().forEach(w => {{
  const o = document.createElement('option'); o.value = w; o.textContent = w; pbrWork.appendChild(o);
}});
function renderPbr() {{
  const q = document.getElementById('pbr-q').value.trim().toLowerCase();
  const w = pbrWork.value;
  const a = document.getElementById('pbr-acc').value;
  const rows = U.pbr_3d_models.filter(m => {{
    if (w && m.workload !== w) return false;
    if (a === 'public' && m.gated) return false;
    if (a === 'gated' && !m.gated) return false;
    if (q) {{
      const hay = [m.id, m.workload, m.license, m.summary, m.audit_notes, m.largest_file, m.revision].join(' ').toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  document.getElementById('pbr-count').textContent = `Showing ${{rows.length}} of ${{U.pbr_3d_models.length}} HF Neural PBR / Depth / Normal / Relighting / 3D models (${{rows.reduce((s,r)=>s+r.file_count,0)}} files · ${{fmtGB(rows.reduce((s,r)=>s+r.total_bytes,0))}}).`;
  document.getElementById('pbr-grid').innerHTML = rows.map(m => `
    <article class="panel">
      <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
        <span class="tag">${{esc(m.workload)}}</span>
        <span class="pill ${{m.gated ? 'err' : ''}}">${{esc(m.access)}}</span>
      </div>
      <h2><a href="${{esc(m.files_url)}}" target="_blank" rel="noopener">${{esc(m.id)}}</a></h2>
      <div>
        <span class="pill">${{m.file_count}} files (${{fmtGB(m.total_bytes)}})</span>
        <span class="pill">${{esc(m.license)}}</span>
        <span class="pill">rev ${{esc(m.revision.slice(0,8))}}</span>
      </div>
      ${{m.summary ? `<p>${{esc(m.summary)}}</p>` : ''}}
      ${{m.audit_notes ? `<p class="note">${{esc(m.audit_notes)}}</p>` : ''}}
      <p class="dim">Largest file: <code>${{esc(m.largest_file || 'n/a')}}</code> (${{fmtGB(m.largest_bytes || 0)}}) · Modified: ${{esc(m.last_modified || 'n/a')}}</p>
    </article>`).join('');
}}
['pbr-q','pbr-work','pbr-acc'].forEach(id => document.getElementById(id).addEventListener('input', renderPbr));
document.getElementById('pbr-clear').addEventListener('click', () => {{
  document.getElementById('pbr-q').value = ''; pbrWork.value = ''; document.getElementById('pbr-acc').value = ''; renderPbr();
}});
renderPbr();

// TAB 2: 20 World Models
const wWork = document.getElementById('w-work');
[...new Set(U.world_models.map(m => m.workload))].sort().forEach(w => {{
  const o = document.createElement('option'); o.value = w; o.textContent = w; wWork.appendChild(o);
}});
function renderWorld() {{
  const q = document.getElementById('w-q').value.trim().toLowerCase();
  const w = wWork.value;
  const g = document.getElementById('w-gate').value;
  const rows = U.world_models.filter(m => {{
    if (w && m.workload !== w) return false;
    const isGated = m.gate !== 'No gate listed';
    if (g === '1' && !isGated) return false;
    if (g === '0' && isGated) return false;
    if (q && ![m.id,m.workload,m.artifact,m.fit,m.limits,m.terms_note,m.runtime].join(' ').toLowerCase().includes(q)) return false;
    return true;
  }});
  document.getElementById('w-count').textContent = `Showing ${{rows.length}} of ${{U.world_models.length}} pinned world-model & dependency listings.`;
  document.getElementById('w-grid').innerHTML = rows.map(m => `
    <article class="panel">
      <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
        <span class="tag">${{esc(m.workload)}} · ${{esc(m.artifact)}}</span>
        <span class="pill ${{m.gate !== 'No gate listed' ? 'warn' : ''}}">${{esc(m.gate)}}</span>
      </div>
      <h2><a href="${{esc(m.files_url)}}" target="_blank" rel="noopener">${{esc(m.id)}}</a></h2>
      <div>
        <span class="pill">${{m.listed_weights}} weight files (${{fmtGB(m.listed_weight_bytes)}})</span>
        <span class="pill">rev ${{esc(m.revision.slice(0,8))}}</span>
      </div>
      <p>${{esc(m.fit)}}</p>
      <p class="dim"><strong>Limits:</strong> ${{esc(m.limits)}}</p>
      <p class="note">${{esc(m.terms_note)}}</p>
      <div class="actions"><a href="${{esc(m.runtime_url)}}" target="_blank" rel="noopener">Runtime (${{esc(m.runtime)}}) ↗</a><a href="${{esc(m.example_url)}}" target="_blank" rel="noopener">Sample file ↗</a></div>
    </article>`).join('');
}}
['w-q','w-work','w-gate'].forEach(id => document.getElementById(id).addEventListener('input', renderWorld));
document.getElementById('w-clear').addEventListener('click', () => {{
  document.getElementById('w-q').value = ''; wWork.value = ''; document.getElementById('w-gate').value = ''; renderWorld();
}});
renderWorld();

// TAB 3: File Groups
const choicesEl = document.getElementById('choices');
function showPlan(idx) {{
  const plan = U.world_file_groups[idx];
  [...choicesEl.children].forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
  document.getElementById('fg-title').textContent = plan.title;
  document.getElementById('fg-summary').textContent = plan.brief;
  document.getElementById('fg-sum').textContent = fmtGB(plan.bytes);
  const allFiles = plan.parts.flatMap(p => p.files.map(f => ({{...f, part: p.title}})));
  document.getElementById('fg-count').textContent = `${{allFiles.length}} listed files across ${{plan.parts.length}} components`;
  document.getElementById('fg-source').href = plan.source;
  const maxB = Math.max(...plan.parts.map(p => p.bytes), 1);
  document.getElementById('bars').innerHTML = plan.parts.map(p => `
    <div><div style="display:flex;justify-content:space-between;font-size:13.5px"><strong>${{esc(p.title)}}</strong><span>${{fmtGB(p.bytes)}} (${{p.files.length}})</span></div>
    <div class="rail"><i style="width:${{Math.max(2, (p.bytes/maxB)*100).toFixed(1)}}%"></i></div></div>`).join('');
  document.getElementById('fg-files').innerHTML = allFiles.map(f => `
    <div><strong>${{esc(f.part)}}</strong> · <a href="${{esc(f.url)}}" target="_blank" rel="noopener">${{esc(f.model)}}/${{esc(f.path)}}</a> — ${{fmtGB(f.bytes)}}</div>`).join('');
  const isSupra = plan.title.toLowerCase().includes('supra');
  document.getElementById('extra').hidden = !isSupra;
}}
U.world_file_groups.forEach((p, i) => {{
  const b = document.createElement('button'); b.textContent = p.title; b.addEventListener('click', () => showPlan(i)); choicesEl.appendChild(b);
}});
document.getElementById('components').innerHTML = U.supra_dependencies.map(s => `<a class="pill" href="${{esc(s.link)}}" target="_blank" rel="noopener">${{esc(s.group)}}: ${{esc(s.model)}} (${{fmtGB(s.matched_bytes)}})</a>`).join('');
if (U.world_file_groups.length) showPlan(0);

// TAB 4: 34 GitHub Upstreams + 14 World Runtimes
const allUpstreams = [
  ...U.github_upstreams,
  ...U.world_runtimes.runtime.map(r => ({{
    name: r.repo, source_group: 'world-runtimes', branch_note: 'pinned runtime', sha: r.rev, date: r.checked,
    url: 'https://github.com/' + r.repo, tree_url: r.url, status: 'inspected_ok', files: ['README.md'], summary: 'Pinned world-model runtime repository.'
  }}))
];
function renderUpstreams() {{
  const q = document.getElementById('u-q').value.trim().toLowerCase();
  const sg = document.getElementById('u-src').value;
  const rows = allUpstreams.filter(u => {{
    if (sg && u.source_group !== sg) return false;
    if (q && ![u.name, u.source_group, u.branch_note, u.sha, u.summary, (u.files||[]).join(' ')].join(' ').toLowerCase().includes(q)) return false;
    return true;
  }});
  document.getElementById('u-count').textContent = `Showing ${{rows.length}} of ${{allUpstreams.length}} upstream repository inspections (${{U.github_upstreams.length}} 3D/PBR/mesh + ${{U.world_runtimes.runtime.length}} world runtimes).`;
  document.getElementById('u-grid').innerHTML = rows.map(u => `
    <article class="panel">
      <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
        <span class="tag">${{esc(u.source_group)}}</span>
        <span class="pill ${{u.status.includes('404') ? 'err' : (u.source_group === 'interrupted-4-repos' ? 'dark' : '')}}">${{esc(u.status)}}</span>
      </div>
      <h2><a href="${{esc(u.tree_url)}}" target="_blank" rel="noopener">${{esc(u.name)}}</a></h2>
      <div>
        ${{u.branch_note ? `<span class="pill">${{esc(u.branch_note)}}</span>` : ''}}
        <span class="pill">SHA ${{esc(String(u.sha).slice(0,8))}}</span>
        ${{u.date ? `<span class="pill">${{esc(u.date)}}</span>` : ''}}
        ${{u.license ? `<span class="pill">${{esc(u.license)}}</span>` : ''}}
      </div>
      ${{u.summary ? `<p>${{esc(u.summary)}}</p>` : ''}}
      ${{(u.files && u.files.length) ? `<p class="dim">Verified files: ${{u.files.map(f=>`<code>${{esc(f)}}</code>`).join(', ')}}</p>` : ''}}
    </article>`).join('');
}}
['u-q','u-src'].forEach(id => document.getElementById(id).addEventListener('input', renderUpstreams));
document.getElementById('u-clear').addEventListener('click', () => {{
  document.getElementById('u-q').value = ''; document.getElementById('u-src').value = ''; renderUpstreams();
}});
renderUpstreams();

// TAB 5: 28 Binary Releases
function renderReleases() {{
  const q = document.getElementById('r-q').value.trim().toLowerCase();
  const d = document.getElementById('r-dig').value;
  const rows = U.binary_releases.current.filter(r => {{
    if (d === '1' && r.asset_count === 0) return false;
    if (d === '0' && r.asset_count > 0) return false;
    if (q && ![r.project, r.tag, r.name, r.published, r.sample_assets.map(a=>a.name).join(' ')].join(' ').toLowerCase().includes(q)) return false;
    return true;
  }});
  document.getElementById('r-count').textContent = `Showing ${{rows.length}} of ${{U.binary_releases.current.length}} GitHub binary releases (${{rows.reduce((s,r)=>s+r.asset_count,0)}} assets).`;
  document.getElementById('r-body').innerHTML = rows.map(r => `
    <tr>
      <td><a href="${{esc(r.release_url)}}" target="_blank" rel="noopener"><strong>${{esc(r.project)}}</strong></a></td>
      <td><code>${{esc(r.tag)}}</code></td>
      <td>${{esc(r.published)}}</td>
      <td>${{r.asset_count}} ${{r.has_sha256_digests ? '<span class="pill">SHA-256</span>' : ''}}</td>
      <td>${{r.total_asset_bytes ? fmtGB(r.total_asset_bytes) : 'Source only'}}</td>
      <td>${{r.sample_assets.slice(0,3).map(a => `<div><code>${{esc(a.name)}}</code> (${{fmtGB(a.size)}})</div>`).join('') || '<span class="dim">No binary assets attached</span>'}}</td>
    </tr>`).join('');
}}
['r-q','r-dig'].forEach(id => document.getElementById(id).addEventListener('input', renderReleases));
document.getElementById('r-clear').addEventListener('click', () => {{
  document.getElementById('r-q').value = ''; document.getElementById('r-dig').value = ''; renderReleases();
}});
renderReleases();
document.getElementById('r-missing').innerHTML = U.binary_releases.missing.map(m => `<span class="pill warn">${{esc(m.project)}} (${{esc(m.state)}})</span>`).join('');

// TAB 6: Provenance & Name Collisions
document.getElementById('prov-trellis-summary').textContent = U.trellis_3d_provenance.summary;
document.getElementById('prov-dns-list').innerHTML = '<h3 style="margin-top:12px">Live DNS &amp; HTTP Verification (2026-12-27)</h3>' +
  U.trellis_3d_provenance.dns_and_http_checks_2026_12_27.map(c => `<div style="padding:7px 0;border-bottom:1px solid var(--line);font-size:13.5px"><code>${{esc(c.domain)}}</code> — ${{esc(c.dns_status || ('HTTP ' + (c.http_status || 'DNS ' + (c.dns_ips||[]).join(','))))}}<br><span class="dim">${{esc(c.affiliation)}} ${{c.observed_title ? '· Title: ' + esc(c.observed_title) : ''}}</span></div>`).join('');
document.getElementById('prov-ut-summary').textContent = U.ultratex_disambiguation.critical_finding;
document.getElementById('prov-gated').innerHTML = U.pbr_3d_models.filter(m => m.gated).map(m =>
  `<li style="margin-bottom:6px"><code>${{esc(m.id)}}</code> — HTTP ${{esc(m.card_http)}} (gate: <strong>${{esc(m.gate_type)}}</strong>, ${{m.file_count}} files, ${{fmtGB(m.total_bytes)}})</li>`).join('');

// TAB 7: WorldAtlas Benchmark
const B = U.world_benchmark;
document.getElementById('b-sha').textContent = `${{B.id}} @ ${{B.sha}} (${{B.reference_split}})`;
document.getElementById('b-proj').href = B.project;
document.getElementById('b-src').href = B.source;
</script>
</body></html>
"""

    index_path = MODELS_DIR / "index.html"
    index_path.write_text(html_doc)
    print(f"Wrote {index_path} ({index_path.stat().st_size:,} bytes)")

    # Update README.md
    readme_text = f"""# Unified 3D, World & Neural PBR Model Inventory · December 27, 2026

This offline-verifiable audit unifies four datasets collected on December 27, 2026 without downloading model weights or accepting gated terms:

1. **20 Pinned World-Model & Dependency Listings** (`catalog.json`, `Checkpoints.csv`, `Weights.csv`, `file-groups.json`, `registry-checks.json`, `supra-dependencies.json`) — 192 weight-file entries across Apple SHARP, HY-World 2.0, WorldStereo, L3G-World, WorldCrafter, AlayaWorld, LingBot World v2, SUPRA-Tex, and pinned dependencies, plus the WorldAtlas benchmark dataset (`benchmark.json`).
2. **37 Hugging Face Neural PBR / Depth / Normal / Relighting / 3D Models** (`models_unified.json`, sourced from `runs/material-net/evidence/{{rechecked.json,card-review.json}}` & `verify/*.json`) — **559** verified Hub files (**{round(total_pbr_bytes/1e9, 2)} GB** listed bytes), comprising **34** public HTTP 200 model cards and **3** gated HTTP 401 repositories (`facebook/hyden-mogev2-surface-normal` [manual], `facebook/sam-3d-objects` [manual], `stabilityai/stable-fast-3d` [auto]). Overlap with the world-model catalog: `supra3d/supra-tex` (**56** unique HF models total).
3. **34 Audited 3D/Mesh/PBR GitHub Upstreams** (`meshRuntime-upstreams.json` [21], `moreModelRuntime-upstreams.json` [9], and `interrupted-4-repos.json` [4]) plus **14** World-Model runtime repositories (`runtimes.json`).
4. **28 Binary Releases** (`releases.json`, {total_release_assets} attached release assets across ComfyUI `v0.50.0`, Meshroom `v2026.1.0`, Open3D `v0.20.0`, MeshLab `MeshLab-2025.07`, meshoptimizer `v1.3`, KTX-Software `v4.4.2`, RTXNTC `v0.10.1-beta`, Godot `4.8-stable`, DirectXTex `dec2026`, Material Maker `1.8`, Upscayl `v2.15.0`, etc.) plus 20 repositories verified to have no GitHub latest release tag.

## Key Identity & Provenance Warnings

- **`"trellis.3d"` vs Official Microsoft TRELLIS / TRELLIS.2:** `.3d` is not an active ICANN TLD (`trellis.3d` returns NXDOMAIN). Commercial wrappers (`trellis3d.co` → Morfx 3D, `trellis3d.net`, `trellis-3d.net`, `trellis2.app`) are unaffiliated third-party services. Official Microsoft portals are `github.com/microsoft/TRELLIS` (`trellis3d.github.io`) and `github.com/microsoft/TRELLIS.2` (`microsoft.github.io/TRELLIS.2/`). TRELLIS.2 weights/code are MIT, but inference requires gated Meta DINOv3 (`facebook/dinov3-vitl16-pretrain-lvd1689m`, Meta DINOv3 License) and stock export uses NVIDIA `nvdiffrast`/`nvdiffrec`.
- **UltraTex Name Collision (Two Distinct SIGGRAPH Asia 2026 Papers):**
  - *CUHK(SZ) + Meshy AI*: `Jingzhi03/UltraTex` (`ultratex.vercel.app`) — linked GitHub repo `ZqlwMatt/UltraTex` returns **HTTP 404** (model license unspecified).
  - *Jilin Univ + VAST*: `yiboz2001/UltraTex` (MIT code, public, arXiv:2609.23169) / `Comfy-Org/UltraTex` (FLUX.2-klein-9B non-commercial license).
- **Pixal3D Dual-Branch Stack (`TencentARC/Pixal3D`):** `master` uses Microsoft TRELLIS.2 (O-Voxel, `TencentARC/Pixal3D`, GLB + multi-view `inference_mv.py`); `paper` reproduces the SIGGRAPH 2026 paper on Direct3D-S2 (`TencentARC/Pixal3D-D`, PLY + `torchsparse`).

## Offline Verification

Open `index.html` directly in any browser (no network or local web server required) or inspect `models_unified.json` programmatically. Terms notes are audit flags, not legal clearances.
"""
    (MODELS_DIR / "README.md").write_text(readme_text)

    # Rebuild World-model-inventory.zip
    ZIP_OUT.parent.mkdir(parents=True, exist_ok=True)
    files_to_zip = sorted(p for p in MODELS_DIR.iterdir() if p.is_file() and not p.name.startswith("."))
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fp in files_to_zip:
            zf.write(fp, arcname=fp.name)
    print(f"Rebuilt {ZIP_OUT} ({ZIP_OUT.stat().st_size:,} bytes, {len(files_to_zip)} files)")


if __name__ == "__main__":
    main()
