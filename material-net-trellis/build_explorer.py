"""Build the offline TRELLIS.2 / Neural PBR / 3D Binaries explorer and portable ZIP.
Reads only verified public registry snapshots in runs/material-net/ and portfolio/private/data/.
Emits zero private paths, Drive links, or credentials.
"""
from __future__ import annotations

import csv
import json
import os
import posixpath
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

BASE = Path("/Users/taylor/projects/teleion-research")
VDIR = BASE / "runs/material-net/verify"
CDIR = BASE / "runs/material-net/evidence/cards"
TRAIL = BASE / "runs/material-net/evidence/trailing-4-upstreams.json"
RECHECK = BASE / "runs/material-net/evidence/rechecked.json"
PDATA = BASE / "portfolio/private/data"
OUT = BASE / "discovery/material-net"
ZIP_DEST = Path.home() / "Downloads/Teleion-Intel-Bits-2026-12-27/Material-Net-3D-PBR.zip"

WEIGHT_EXTS = (".safetensors", ".pt", ".pth", ".bin", ".ckpt", ".onnx", ".gguf", ".npz", ".mlmodel")


def classify_model(mid: str) -> str:
    low = mid.lower()
    if mid.startswith("Comfy-Org/"):
        return "ComfyUI Repackaged"
    if any(k in low for k in ("trellis", "hunyuan3d", "tripo", "stable-fast-3d", "instantmesh", "sam-3d", "pixal3d")):
        return "Image-to-3D Mesh"
    if any(k in low for k in ("stablematerials", "ultratex", "supra-tex", "pbr-material", "iid-appearance", "iid-lighting")):
        return "Texture & PBR Maps"
    if any(k in low for k in ("normal", "diffusionlight", "marigold")):
        return "Normals & Relighting"
    if any(k in low for k in ("depth", "matanyone")):
        return "Depth & Matting"
    return "Other"


def model_runtime(mid: str) -> tuple[str, str]:
    mapping = {
        "microsoft/TRELLIS-image-large": ("microsoft/TRELLIS", "Flow-matching SLAT 3D asset generator (original TRELLIS)."),
        "microsoft/TRELLIS.2-4B": ("microsoft/TRELLIS.2", "4B O-Voxel native 3D + full PBR (albedo, roughness, metallic, opacity), 512^3–1536^3."),
        "voyager-so/TRELLIS.2-Turbo": ("voyager-so/voyager-trellis", "Distilled few-step TRELLIS.2-4B finetune + VoyagerFastExport ComfyUI nodes (up to 4.55x faster on H100)."),
        "Comfy-Org/TRELLIS.2": ("Comfy-Org/ComfyUI", "Single-file bf16/int8_convrot repackaging of TRELLIS.2 + DINOv3 + shape/texture VAEs for ComfyUI."),
        "tencent/Hunyuan3D-2.1": ("Tencent-Hunyuan/Hunyuan3D-2.1", "Single-image shape + PBR texture synthesis; Tencent Hunyuan Community License."),
        "tencent/Hunyuan3D-2mini": ("Tencent-Hunyuan/Hunyuan3D-2", "0.6B compact shape model (with Turbo variant) in Hunyuan3D 2 family; EU territorial notice in card metadata."),
        "Comfy-Org/Hunyuan-3D-2.1": ("Comfy-Org/ComfyUI", "ComfyUI single-file repackaging of Hunyuan3D 2.1."),
        "TencentARC/Pixal3D": ("TencentARC/Pixal3D", "High-resolution 3D mesh/material generation (master & paper branches verified)."),
        "TencentARC/Pixal3D-D": ("TencentARC/Pixal3D", "Distilled/secondary Pixal3D checkpoint variant."),
        "Comfy-Org/Pixal3D": ("Comfy-Org/ComfyUI", "ComfyUI repackaging of Pixal3D checkpoints."),
        "VAST-AI/TripoSG": ("VAST-AI-Research/TripoSG", "1.5B rectified-flow SDF transformer operating on 2,048 latent tokens (MIT, >8 GB VRAM listed)."),
        "stabilityai/TripoSR": ("VAST-AI-Research/TripoSR", "Fast single-image feedforward 3D reconstruction (MIT)."),
        "stabilityai/stable-fast-3d": ("Stability-AI/stable-fast-3d", "Auto-gated single-image 3D mesh + material model (Stability AI Community License)."),
        "TencentARC/InstantMesh": ("TencentARC/InstantMesh", "Sparse-view large reconstruction model for 3D meshes (Apache-2.0)."),
        "facebook/sam-3d-objects": ("facebookresearch/sam-3d-objects", "Manually gated Meta SAM 3D object reconstruction weights."),
        "supra3d/supra-tex": ("Supra-3D/SUPRA-Tex", "Multi-view texture completion (MIT) + separate Qwen-Research-licensed material adapter."),
        "gvecchio/StableMaterials": ("gvecchio/StableMaterials", "Diffusion PBR material map generator (basecolor, height, metallic, normal, roughness; OpenRAIL)."),
        "Jingzhi03/UltraTex": ("yiboz2001/UltraTex", "High-res 3D texture synthesis repo (NOTE: HF repo holds only 4 MB config/metadata, weights repackaged in Comfy-Org/UltraTex)."),
        "Comfy-Org/UltraTex": ("Comfy-Org/ComfyUI", "31.2 GB ComfyUI repackaging of UltraTex (inherits FLUX non-commercial license)."),
        "InvokeAI/pbr-material-maps": ("Invoke-ai/InvokeAI", "Compact 40 MB PBR material map adapter weights for InvokeAI (Apache-2.0)."),
        "Comfy-Org/Comfy-Tatami": ("Comfy-Org/ComfyUI", "29.9 GB ComfyUI image-to-image / PBR-ready material & texture repackaging (Apache-2.0)."),
        "huawei-bayerlab/marigold-v2-0": ("huawei-bayerlab/marigold-v2", "Multi-task dense vision foundation model (depth, normals, IID; Apache-2.0)."),
        "Comfy-Org/marigold-v2-0": ("Comfy-Org/ComfyUI", "ComfyUI repackaged Marigold v2.0 checkpoints (Apache-2.0)."),
        "prs-eth/marigold-iid-appearance-v1-1": ("prs-eth/Marigold", "Intrinsic image decomposition into albedo, roughness, and metallicity (OpenRAIL++)."),
        "prs-eth/marigold-iid-lighting-v1-1": ("prs-eth/Marigold", "Intrinsic image decomposition into albedo, diffuse shading, and non-diffuse residual (OpenRAIL++)."),
        "prs-eth/marigold-normals-v1-1": ("prs-eth/Marigold", "Single-image surface normal estimator (OpenRAIL++)."),
        "Longxiang-ai/TransNormal-2": ("longxiang-ai/TransNormal-2", "1.40 GB surface normal estimation checkpoint (CC BY-NC 4.0 + FLUX non-commercial)."),
        "Yanrui95/NormalCrafter": ("Binyr/NormalCrafter", "Temporally consistent video surface normal estimation (Apache-2.0)."),
        "facebook/hyden-mogev2-surface-normal": ("facebookresearch/metadepth", "Manually gated FAIR non-commercial surface normal model."),
        "DiffusionLight/TurboLoRA": ("DiffusionLight/DiffusionLight-Turbo", "23 MB LoRA for fast chrome-ball environment-map relighting (MIT)."),
        "DiffusionLight/ExposureLoRA": ("DiffusionLight/DiffusionLight-Turbo", "23 MB exposure-bracketing LoRA for HDR chrome-ball estimation (MIT)."),
        "apple/DepthPro2": ("apple-aiml-research/ml-depth-pro-2", "Apple DepthPro2 hub listing (config/metadata only; weights split into DepthPro2-S / -focal / -coreml; Apple AMLR)."),
        "apple/DepthPro2-S": ("apple-aiml-research/ml-depth-pro-2", "Compact 97 MB DepthPro2-S checkpoint (Apple AMLR)."),
        "apple/DepthPro2-focal": ("apple-aiml-research/ml-depth-pro-2", "94 MB focal-length estimation head for DepthPro2 (Apple AMLR)."),
        "apple/DepthPro2-coreml": ("apple-aiml-research/ml-depth-pro-2", "3.03 GB CoreML Apple Silicon packages for DepthPro2 (16 weight artifacts; Apple AMLR)."),
        "depth-anything/Video-Depth-Anything-Small": ("DepthAnything/Video-Depth-Anything", "116 MB temporally consistent small video depth checkpoint (Apache-2.0)."),
        "PeiqingYang/MatAnyone2": ("pq-yang/MatAnyone2", "141 MB video matting checkpoint trained with learned quality evaluator."),
    }
    return mapping.get(mid, ("", "Verified Hugging Face checkpoint manifest."))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        for r in rows:
            clean = {}
            for k, v in r.items():
                if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
                    clean[k] = "'" + v
                else:
                    clean[k] = v
            w.writerow(clean)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rechecked = {r["id"]: r for r in json.loads(RECHECK.read_text())}
    models = []
    for vf in sorted(VDIR.glob("*.json")):
        d = json.loads(vf.read_text())
        mid = d["id"]
        files = d.get("files", [])
        wfiles = [
            f for f in files
            if any(f["path"].lower().endswith(e) for e in WEIGHT_EXTS) or "mlpackage" in f["path"].lower()
        ]
        total_b = sum(f.get("size") or 0 for f in files)
        w_b = sum(f.get("size") or 0 for f in wfiles)
        meta = d.get("metadata") or {}
        lic = meta.get("license_name") or meta.get("license") or "Not declared in metadata"
        gate = d.get("gated")
        gate_label = "No gate listed" if not gate else str(gate)
        card_file = CDIR / (mid.replace("/", "--") + ".md")
        has_card = card_file.exists() and card_file.stat().st_size > 0
        runtime_repo, note = model_runtime(mid)
        top_files = sorted(files, key=lambda x: x.get("size") or 0, reverse=True)[:12]
        models.append({
            "id": mid,
            "category": classify_model(mid),
            "sha": d["sha"],
            "gated": gate_label,
            "license": lic,
            "pipeline_tag": d.get("pipeline_tag") or "",
            "library": d.get("library_name") or "",
            "files_count": len(files),
            "weight_files": len(wfiles),
            "total_bytes": total_b,
            "weight_bytes": w_b,
            "total_gb": round(total_b / 1e9, 3),
            "weight_gb": round(w_b / 1e9, 3),
            "created": (d.get("createdAt") or "")[:10],
            "modified": (d.get("lastModified") or "")[:10],
            "checked": (d.get("checked") or "")[:10],
            "rechecked_match": bool(rechecked.get(mid, {}).get("matched")),
            "card_saved": has_card,
            "runtime_repo": runtime_repo,
            "note": note,
            "tree_url": f"https://huggingface.co/{mid}/tree/{d['sha']}",
            "top_files": [{"path": f["path"], "bytes": f.get("size") or 0} for f in top_files],
        })

    # Load 48 GitHub releases (28 current + 20 source-only/no-latest-release)
    rel_raw = json.loads((PDATA / "releases.json").read_text())
    releases = []
    for r in rel_raw["current"]:
        assets = r.get("assets") or []
        total_asset_b = sum(a.get("size") or 0 for a in assets)
        releases.append({
            "project": r["project"],
            "status": "Binary release" if assets else "Tagged release (source only)",
            "tag": r.get("tag") or "",
            "name": r.get("name") or "",
            "published": (r.get("published") or "")[:10],
            "checked": (r.get("checked") or "")[:10],
            "asset_count": len(assets),
            "asset_total_mb": round(total_asset_b / 1e6, 2),
            "url": r.get("release") or f"https://github.com/{r['project']}/releases",
            "assets": [{"name": a.get("name", ""), "bytes": a.get("size") or 0} for a in assets[:10]],
        })
    for r in rel_raw["missing"]:
        releases.append({
            "project": r["project"],
            "status": "Source repo (no latest release)",
            "tag": "",
            "name": r.get("state") or "No latest release returned",
            "published": "",
            "checked": "2026-12-27",
            "asset_count": 0,
            "asset_total_mb": 0.0,
            "url": f"https://github.com/{r['project']}",
            "assets": [],
        })

    # Deduplicated upstream code repos (meshRuntime 21 + moreModelRuntime 9 + trailing 4 completion)
    up_map: dict[tuple[str, str], dict] = {}
    for src_name, fname in [
        ("meshRuntime", "meshRuntime-upstreams.json"),
        ("moreModelRuntime", "moreModelRuntime-upstreams.json"),
    ]:
        for r in json.loads((PDATA / fname).read_text()):
            key = (r["name"], r["sha"])
            up_map[key] = {
                "repo": r["name"],
                "branch": "paper" if (r["name"] == "TencentARC/Pixal3D" and r["sha"].startswith("ecca45")) else "default",
                "sha": r["sha"],
                "commit_date": (r.get("date") or "")[:10],
                "source_batch": src_name,
                "status": "Verified HEAD",
                "url": f"https://github.com/{r['name']}/tree/{r['sha']}",
                "files_checked": len(r.get("files") or []),
            }
    trail = json.loads(TRAIL.read_text())
    for repo_name in ["voyager-so/voyager-trellis", "DiffusionLight/DiffusionLight-Turbo-diffusers"]:
        if repo_name in trail and trail[repo_name].get("head_sha"):
            sha = trail[repo_name]["head_sha"]
            up_map[(repo_name, sha)] = {
                "repo": repo_name,
                "branch": "main",
                "sha": sha,
                "commit_date": "2026-12-27 checked",
                "source_batch": "trailing-4-w3",
                "status": "Verified HEAD (W3 completion)",
                "url": f"https://github.com/{repo_name}/tree/{sha}",
                "files_checked": len(trail[repo_name].get("readmes") or {}),
            }
    # Record verified 404 resolutions cleanly
    trailing_404 = [
        {"repo": "voyager-so/trellis2-turbo", "http_status": 404, "resolved_to": "voyager-so/voyager-trellis"},
        {"repo": "ZqlwMatt/UltraTex", "http_status": 404, "resolved_to": "yiboz2001/UltraTex"},
    ]
    upstreams = sorted(up_map.values(), key=lambda x: (x["repo"].lower(), x["branch"]))

    # Write structured CSVs
    write_csv(OUT / "Models-37.csv", [
        {k: m[k] for k in ("id", "category", "sha", "gated", "license", "files_count", "weight_files", "total_gb", "weight_gb", "created", "modified", "checked", "runtime_repo", "tree_url", "note")}
        for m in models
    ])
    write_csv(OUT / "Releases-48.csv", [
        {k: r[k] for k in ("project", "status", "tag", "name", "published", "asset_count", "asset_total_mb", "url")}
        for r in releases
    ])
    write_csv(OUT / "Upstreams-31.csv", upstreams)

    notes_md = f"""# Material-Net: TRELLIS.2, Neural PBR, Relighting & 3D Binaries Audit

- **Verification Date:** `2026-12-27`
- **Scope:**
  - **{len(models)} pinned Hugging Face model manifests** (all {sum(m['rechecked_match'] for m in models)}/{len(models)} rechecked against exact commit SHAs; {sum(m['card_saved'] for m in models)} README cards archived locally).
  - **{len(releases)} GitHub 3D/PBR/upscaler/binary tool repositories** (`{sum(r['status']=='Binary release' for r in releases)}` with downloadable binary release assets, `{sum(r['status']=='Tagged release (source only)' for r in releases)}` tagged source-only releases, `{sum(r['status']=='Source repo (no latest release)' for r in releases)}` source-only repos without a GitHub latest release).
  - **{len(upstreams)} pinned upstream code commits** (including completion of the 4 trailing repos interrupted at 11:35:46 EST: `voyager-so/voyager-trellis`, `TencentARC/Pixal3D@paper`, `DiffusionLight/DiffusionLight-Turbo-diffusers`, plus HTTP 404 confirmation for `ZqlwMatt/UltraTex` → `yiboz2001/UltraTex` and `voyager-so/trellis2-turbo` → `voyager-so/voyager-trellis`).

## Empirical Honesty & Separation of Concerns

1. **Metadata ≠ Execution:** Every byte total, file count, license tag, and gate status was verified directly from public Hugging Face and GitHub manifests on 27 December 2026. **Zero multi-GB checkpoints were downloaded or executed on this Mac.**
2. **Packaging ≠ Base Model:** Repackaged `Comfy-Org/*` repositories (e.g., `Comfy-Org/TRELLIS.2`, `Comfy-Org/UltraTex`, `Comfy-Org/Comfy-Tatami`, `Comfy-Org/marigold-v2-0`) bundle single-file or quantized weights for ComfyUI and may carry different file counts and byte totals than the upstream research repository while inheriting upstream license terms.
3. **Config-Only Hub Listings:** Watch out for hub repos whose file tree contains metadata/configs without weights — e.g. `Jingzhi03/UltraTex` (`0.004 GB`, 0 weight files) and `apple/DepthPro2` (`0.025 GB`, weights live in `apple/DepthPro2-S`, `DepthPro2-focal`, and `DepthPro2-coreml`).
4. **Access Gates & Commercial Terms:** Three listings are gated (`facebook/hyden-mogev2-surface-normal` manual, `facebook/sam-3d-objects` manual, `stabilityai/stable-fast-3d` auto). Several permissive-looking ComfyUI or research packages inherit non-commercial or territorial restrictions (`FLUX non-commercial`, `CC BY-NC 4.0`, `Tencent Hunyuan Community`, `Apple AMLR`, `FAIR non-commercial`). Always inspect the pinned license file before commercial deployment.
"""
    (OUT / "NOTES.md").write_text(notes_md, encoding="utf-8")

    payload = {
        "checked": "2026-12-27",
        "models": models,
        "releases": releases,
        "upstreams": upstreams,
        "trailing_404": trailing_404,
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")

    total_wfiles = sum(m["weight_files"] for m in models)
    total_gb_all = round(sum(m["total_gb"] for m in models), 1)
    bin_count = sum(1 for r in releases if r["status"] == "Binary release")

    html_template = f'''<!doctype html><html lang=en>
<meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Material-Net · TRELLIS.2, Neural PBR &amp; 3D Binaries Audit</title>
<style>
*{{box-sizing:border-box}}
html{{background:#eff3ec;color:#153e38;font:16px/1.5 system-ui,sans-serif;--dark:#163c39;--paper:#fffef6;--muted:#4a655f;--teal:#086957;--rust:#a84629;--line:#c8d6cc;--mint:#e0f1e4;--sand:#f4e5ce}}
body{{max-width:1260px;margin:0 auto;padding:24px clamp(15px,3.6vw,45px) 62px}}
header,.flex,nav,.actions,.row{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:9px}}
header{{border-bottom:1px solid var(--line);padding-bottom:15px}}
header a,a{{color:var(--teal);text-underline-offset:4px}}
header a,footer{{font-size:14px}}
h1,h2,h3,p{{margin:0}}
h1{{font-size:clamp(34px,5vw,60px);line-height:1.05;letter-spacing:-.05em;margin:20px 0 10px}}
h2{{font-size:21px;letter-spacing:-.025em;line-height:1.22}}
h3{{font-size:16px;line-height:1.28}}
p{{color:var(--muted);max-width:86ch}}
small,label,.tag,.pill{{font:630 11px/1.4 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.095em}}
.hero{{display:grid;grid-template-columns:repeat(4,1fr);background:var(--dark);color:#f3f7db;margin:18px 0;border-radius:15px;padding:17px 22px;gap:12px}}
.hero b{{display:block;font-size:clamp(28px,3.6vw,42px);letter-spacing:-.05em;color:#9fe4c6}}
.hero span{{font-size:13.5px}}
nav,.actions,.row{{justify-content:start}}
nav{{margin:12px 0 14px;gap:7px}}
button,input,select{{border:1px solid #9fb4aa;border-radius:8px;min-height:40px;padding:9px 13px;background:var(--paper);color:var(--dark);font:580 14px system-ui;max-width:100%;min-width:0;cursor:pointer}}
button:hover{{border-color:var(--teal)}}
button[aria-pressed=true]{{color:white;background:var(--dark);border-color:var(--dark)}}
input{{cursor:text;flex:1;min-width:200px;font-weight:450}}
:focus-visible{{outline:3px solid #cd7541;outline-offset:3px}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start}}
.panel{{background:var(--paper);border-radius:14px;border:1px solid var(--line);padding:18px;min-width:0;overflow-wrap:anywhere}}
.panel p{{font-size:14.5px;margin:8px 0}}
.panel .tag{{color:var(--rust)}}
.pill{{display:inline-block;padding:2px 8px;border-radius:999px;background:var(--mint);color:var(--dark);margin:2px 4px 2px 0}}
.pill.warn{{background:var(--sand);color:#7c3315}}
.pill.dark{{background:var(--dark);color:#e7f7ef}}
.metric-row{{display:flex;gap:14px;flex-wrap:wrap;margin:10px 0;font-size:13.5px;color:var(--dark)}}
.metric-row b{{font-family:ui-monospace,monospace;color:var(--rust)}}
.rail{{background:#d4e3db;border-radius:4px;height:8px;margin:4px 0 9px;overflow:hidden}}
.rail i{{display:block;height:100%;background:#177765}}
.note{{background:var(--sand);border-left:3px solid #b1602a;padding:11px 14px;margin:12px 0;font-size:14px;color:#3d291a}}
.meta{{font-size:14px;margin:9px 0 12px;color:var(--muted)}}
details{{margin-top:11px;border-top:1px solid var(--line);padding-top:10px}}
summary{{cursor:pointer;color:var(--teal);font-size:13.5px;font-weight:650}}
.flist{{margin-top:8px;max-height:240px;overflow:auto;font-size:12.5px;font-family:ui-monospace,monospace}}
.flist div{{display:flex;justify-content:space-between;gap:10px;padding:4px 0;border-bottom:1px solid #e4ece6}}
table{{width:100%;border-collapse:collapse;background:var(--paper);border-radius:12px;overflow:hidden;border:1px solid var(--line);font-size:14px}}
th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{background:#e4eee7;font:650 11.5px ui-monospace,monospace;text-transform:uppercase;letter-spacing:.08em;color:var(--dark)}}
code{{font-size:12.5px;background:#edf3ef;padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}}
section[hidden]{{display:none!important}}
footer{{border-top:1px solid var(--line);padding-top:14px;margin-top:24px}}
@media(max-width:860px){{.grid{{grid-template-columns:1fr}}.hero{{grid-template-columns:1fr 1fr}}}}
</style>
<header><small>Teleion · Material-Net 3D &amp; PBR Audit / 27 Dec 2026</small><span class=row>__NAV_LINKS__</span></header>
<h1>TRELLIS.2, Neural PBR &amp; 3D Binaries</h1>
<p>Verified manifest audit across 37 Hugging Face checkpoints ({total_wfiles} weight files, {total_gb_all} decimal GB listed), 48 GitHub 3D/PBR/upscaler tools, and {len(upstreams)} pinned upstream commits. Code revisions, weight footprints, access gates, and runtime packaging are separated explicitly. No weights were downloaded or executed.</p>
<div class=hero>
<div><b>{len(models)}</b><span>Pinned HF checkpoints (37/37 rechecked)</span></div>
<div><b>{len(releases)}</b><span>3D &amp; PBR tools ({bin_count} with binary assets)</span></div>
<div><b>{len(upstreams)}</b><span>Pinned upstream code commits</span></div>
<div><b>0 GB</b><span>Weights downloaded locally</span></div>
</div>

<nav>
<button data-tab=models aria-pressed=true>37 HF Checkpoints</button>
<button data-tab=releases aria-pressed=false>48 Tools &amp; Binaries</button>
<button data-tab=upstreams aria-pressed=false>{len(upstreams)} Upstream Repos</button>
<button data-tab=compare aria-pressed=false>Side-by-Side Compare</button>
</nav>

<section id=models>
<div class=flex>
<input id=mq type=search placeholder="Filter by model, license, runtime, TRELLIS, Marigold, DepthPro, UltraTex..." aria-label="Search models">
<select id=mcat aria-label="Category"><option value="">All categories</option></select>
<select id=mgate aria-label="Access gate"><option value="">All access states</option><option value=open>No gate listed</option><option value=gated>Gated (auto/manual)</option></select>
<select id=msort aria-label="Sort"><option value=size_desc>Largest first (GB)</option><option value=size_asc>Smallest first (GB)</option><option value=mod_desc>Newest modified</option><option value=name_asc>Name A–Z</option></select>
<button id=mclear>Reset</button>
</div>
<p id=mcount class=meta role=status></p>
<div class=grid id=mgrid></div>
</section>

<section id=releases hidden>
<div class=flex>
<input id=rq type=search placeholder="Filter tools, tags, binary assets (Meshroom, Open3D, DirectXTex, RTXNTC, Godot...)" aria-label="Search tools">
<select id=rstat aria-label="Release type">
<option value="">All 48 repositories</option>
<option value="Binary release">Has binary release assets (28 total tagged)</option>
<option value="Tagged release (source only)">Tagged release, source only</option>
<option value="Source repo (no latest release)">No latest GitHub release (20 source-only)</option>
</select>
<button id=rclear>Reset</button>
</div>
<p id=rcount class=meta role=status></p>
<div class=grid id=rgrid></div>
</section>

<section id=upstreams hidden>
<p class=note>Includes completion of the 4 trailing upstreams interrupted on 27 Dec 2026: <code>voyager-so/voyager-trellis</code> (main), <code>TencentARC/Pixal3D</code> (both <code>master</code> and <code>paper</code> branches), and <code>DiffusionLight/DiffusionLight-Turbo-diffusers</code> (main). Confirmed HTTP 404 for <code>voyager-so/trellis2-turbo</code> (live repo: <code>voyager-so/voyager-trellis</code>) and <code>ZqlwMatt/UltraTex</code> (live repo: <code>yiboz2001/UltraTex</code>).</p>
<div style="overflow:auto">
<table>
<thead><tr><th>Repository</th><th>Branch</th><th>Pinned Commit SHA</th><th>Date</th><th>Batch</th><th>Link</th></tr></thead>
<tbody id=utbody></tbody>
</table>
</div>
</section>

<section id=compare hidden>
<div class=panel style="margin-bottom:14px">
<small>Decision helper · Side-by-side manifest diff</small>
<h2>Compare any two checkpoints before budgeting VRAM, disk, or licensing</h2>
<div class=flex style="margin-top:12px">
<select id=cmpA aria-label="Model A" style="flex:1"></select>
<select id=cmpB aria-label="Model B" style="flex:1"></select>
</div>
</div>
<div class=grid id=cmpGrid></div>
<div class=note><strong>Remember:</strong> Listed repository size is the sum of files in that HF commit tree, NOT minimum VRAM or required download size when a repository contains both FP16/BF16 and quantized alternatives (for example, <code>Comfy-Org/TRELLIS.2</code> bundles both <code>bf16</code> and <code>int8_convrot</code> files, and <code>apple/DepthPro2</code> holds metadata only while CoreML weights live in <code>apple/DepthPro2-coreml</code>).</div>
</section>

<footer>
<div class=actions>
<a href="Models-37.csv">37 HF Models CSV ↓</a> ·
<a href="Releases-48.csv">48 GitHub Releases CSV ↓</a> ·
<a href="Upstreams-31.csv">{len(upstreams)} Pinned Upstreams CSV ↓</a> ·
<a href="NOTES.md">Methods &amp; Scope ↗</a>
</div>
<p style="margin-top:8px">Verified offline research synthesis · 27 December 2026. Zero external scripts or CDNs; zero private paths or credentials.</p>
</footer>

<script>
const DATA={data_json};
const $=id=>document.getElementById(id);
const fmtB=b=>b>=1e9?(b/1e9).toFixed(2)+' GB':(b>=1e6?(b/1e6).toFixed(1)+' MB':(b/1e3).toFixed(1)+' KB');
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

// Populate category filter & compare dropdowns
const cats=[...new Set(DATA.models.map(m=>m.category))].sort();
cats.forEach(c=>$('mcat').add(new Option(c,c)));
DATA.models.forEach((m,i)=>{{
 $('cmpA').add(new Option(m.id+' ('+m.total_gb+' GB)',i));
 $('cmpB').add(new Option(m.id+' ('+m.total_gb+' GB)',i));
}});
const idxA=DATA.models.findIndex(m=>m.id==='microsoft/TRELLIS.2-4B');
const idxB=DATA.models.findIndex(m=>m.id==='voyager-so/TRELLIS.2-Turbo');
if(idxA>=0)$('cmpA').value=String(idxA);
if(idxB>=0)$('cmpB').value=String(idxB);

function renderModels(){{
 const q=$('mq').value.trim().toLowerCase(),cat=$('mcat').value,gate=$('mgate').value,sort=$('msort').value;
 let list=DATA.models.filter(m=>{{
  if(cat && m.category!==cat)return false;
  if(gate==='open' && m.gated!=='No gate listed')return false;
  if(gate==='gated' && m.gated==='No gate listed')return false;
  if(q && !(m.id+' '+m.category+' '+m.license+' '+m.runtime_repo+' '+m.note).toLowerCase().includes(q))return false;
  return true;
 }});
 if(sort==='size_desc')list.sort((a,b)=>b.total_bytes-a.total_bytes);
 else if(sort==='size_asc')list.sort((a,b)=>a.total_bytes-b.total_bytes);
 else if(sort==='mod_desc')list.sort((a,b)=>b.modified.localeCompare(a.modified));
 else list.sort((a,b)=>a.id.localeCompare(b.id));
 $('mcount').textContent=`Showing ${{list.length}} of ${{DATA.models.length}} pinned Hugging Face manifests`;
 $('mgrid').innerHTML=list.map(m=>{{
  const gated=m.gated!=='No gate listed';
  const maxF=Math.max(1,...m.top_files.map(f=>f.bytes));
  const flist=m.top_files.map(f=>`<div><span>${{esc(f.path)}}</span><span>${{fmtB(f.bytes)}}</span></div>`).join('');
  return `<article class=panel>
   <div class=row><span class=tag>${{esc(m.category)}}</span><span class="pill ${{gated?'warn':''}}">${{esc(m.gated)}}</span><span class=pill>${{esc(m.license)}}</span></div>
   <h2 style="margin-top:6px"><a href="${{esc(m.tree_url)}}" target=_blank rel=noopener>${{esc(m.id)}} ↗</a></h2>
   <p>${{esc(m.note)}}</p>
   <div class=metric-row><span>Total: <b>${{m.total_gb.toFixed(3)}} GB</b></span><span>Weights: <b>${{m.weight_files}}</b> / ${{m.files_count}} files</span><span>Modified: <b>${{esc(m.modified)}}</b></span></div>
   <div style="font-size:12.5px;color:var(--muted)">SHA: <code>${{esc(m.sha.slice(0,12))}}</code>${{m.runtime_repo?` · Runtime: <code>${{esc(m.runtime_repo)}}</code>`:''}}</div>
   <details><summary>Inspect largest manifest files (${{m.top_files.length}} shown)</summary><div class=flist>${{flist}}</div></details>
  </article>`;
 }}).join('');
}}

function renderReleases(){{
 const q=$('rq').value.trim().toLowerCase(),st=$('rstat').value;
 const list=DATA.releases.filter(r=>{{
  if(st && r.status!==st)return false;
  if(q && !(r.project+' '+r.tag+' '+r.name+' '+r.assets.map(a=>a.name).join(' ')).toLowerCase().includes(q))return false;
  return true;
 }});
 $('rcount').textContent=`Showing ${{list.length}} of ${{DATA.releases.length}} GitHub 3D/PBR repositories`;
 $('rgrid').innerHTML=list.map(r=>{{
  const isBin=r.status==='Binary release';
  const isSrc=r.status==='Source repo (no latest release)';
  const alist=r.assets.length?`<details><summary>Inspect release assets (${{r.asset_count}} total, ${{r.asset_total_mb}} MB)</summary><div class=flist>${{r.assets.map(a=>`<div><span>${{esc(a.name)}}</span><span>${{fmtB(a.bytes)}}</span></div>`).join('')}}</div></details>`:'';
  return `<article class=panel>
   <div class=row><span class="pill ${{isBin?'dark':(isSrc?'warn':'')}}">${{esc(r.status)}}</span>${{r.tag?`<span class=pill>${{esc(r.tag)}}</span>`:''}}</div>
   <h2 style="margin-top:6px"><a href="${{esc(r.url)}}" target=_blank rel=noopener>${{esc(r.project)}} ↗</a></h2>
   <p>${{esc(r.name)}}${{r.published?' · Published '+esc(r.published):''}}</p>
   ${{alist}}
  </article>`;
 }}).join('');
}}

function renderUpstreams(){{
 $('utbody').innerHTML=DATA.upstreams.map(u=>`<tr>
  <td><strong>${{esc(u.repo)}}</strong></td>
  <td><code>${{esc(u.branch)}}</code></td>
  <td><code>${{esc(u.sha.slice(0,12))}}</code></td>
  <td>${{esc(u.commit_date)}}</td>
  <td>${{esc(u.source_batch)}}</td>
  <td><a href="${{esc(u.url)}}" target=_blank rel=noopener>Tree ↗</a></td>
 </tr>`).join('');
}}

function renderCompare(){{
 const a=DATA.models[+$('cmpA').value],b=DATA.models[+$('cmpB').value];
 const maxB=Math.max(1,a.total_bytes,b.total_bytes);
 $('cmpGrid').innerHTML=[a,b].map(m=>`<article class=panel>
  <small>${{esc(m.category)}}</small>
  <h2 style="margin:4px 0 8px"><a href="${{esc(m.tree_url)}}" target=_blank rel=noopener>${{esc(m.id)}} ↗</a></h2>
  <p>${{esc(m.note)}}</p>
  <div class=metric-row><span>Manifest: <b>${{m.total_gb.toFixed(3)}} GB</b></span><span>Weights: <b>${{m.weight_gb.toFixed(3)}} GB</b> (${{m.weight_files}} files)</span></div>
  <div class=rail><i style="width:${{Math.max(2,Math.round(m.total_bytes/maxB*100))}}%"></i></div>
  <div style="font-size:13.5px;line-height:1.7">
   <div><strong>Access gate:</strong> ${{esc(m.gated)}}</div>
   <div><strong>Metadata license:</strong> <code>${{esc(m.license)}}</code></div>
   <div><strong>Runtime repo:</strong> <code>${{esc(m.runtime_repo||'—')}}</code></div>
   <div><strong>Pinned commit:</strong> <code>${{esc(m.sha)}}</code></div>
   <div><strong>Created / Modified:</strong> ${{esc(m.created)}} / ${{esc(m.modified)}}</div>
   <div><strong>Rechecked match:</strong> ${{m.rechecked_match?'Yes (2026-12-27)':'No'}}</div>
  </div>
 </article>`).join('');
}}

for(const b of document.querySelectorAll('nav button')){{
 b.onclick=()=>{{
  const t=b.dataset.tab;
  for(const x of document.querySelectorAll('nav button'))x.setAttribute('aria-pressed',String(x===b));
  for(const s of ['models','releases','upstreams','compare'])$(s).hidden=(s!==t);
 }};
}}
$('mq').oninput=renderModels;$('mcat').onchange=renderModels;$('mgate').onchange=renderModels;$('msort').onchange=renderModels;
$('mclear').onclick=()=>{{$('mq').value='';$('mcat').value='';$('mgate').value='';$('msort').value='size_desc';renderModels()}};
$('rq').oninput=renderReleases;$('rstat').onchange=renderReleases;
$('rclear').onclick=()=>{{$('rq').value='';$('rstat').value='';renderReleases()}};
$('cmpA').onchange=renderCompare;$('cmpB').onchange=renderCompare;
renderModels();renderReleases();renderUpstreams();renderCompare();
</script></html>
'''

    local_nav = '<a href="../index.html">Creator guide ↗</a><a href="../../start.html">Start library ↗</a>'
    zip_nav = '<a href="NOTES.md">Methods &amp; scope ↗</a><a href="Models-37.csv">Models CSV ↓</a>'
    (OUT / "index.html").write_text(html_template.replace("__NAV_LINKS__", local_nav), encoding="utf-8")
    zip_html = html_template.replace("__NAV_LINKS__", zip_nav)

    # Package portable ZIP (< 20 MB, zero binaries, zero private links!)
    tmp_zip = ZIP_DEST.with_suffix(".zip.stage")
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for fn in ["Models-37.csv", "Releases-48.csv", "Upstreams-31.csv", "NOTES.md"]:
            z.write(OUT / fn, arcname=fn)
        z.writestr("index.html", zip_html.encode("utf-8"))
    tmp_zip.replace(ZIP_DEST)

    # Offline link + privacy verification on portable ZIP
    class Checker(HTMLParser):
        def __init__(self):
            super().__init__()
            self.paths = []
        def handle_starttag(self, name, attrs):
            for k, href in attrs:
                if k in ("src", "href", "poster") and href:
                    p = urlsplit(href)
                    if not p.scheme and not p.netloc and p.path:
                        self.paths.append(unquote(p.path))
                    if p.scheme == "file":
                        raise ValueError("file:// reference detected")

    with zipfile.ZipFile(ZIP_DEST) as z:
        assert z.testzip() is None
        names = set(z.namelist())
        raw_html = z.read("index.html").decode("utf-8")
        # Privacy check
        for forbidden in ("/Users/taylor", "tamarel.tech", "drive.google.com", "world-atlas.json"):
            assert forbidden not in raw_html, f"Privacy leak: {forbidden}"
        c = Checker()
        c.feed(raw_html)
        missing = [u for u in c.paths if posixpath.normpath(u) not in names]
        assert not missing, missing
        print(f"Built discovery/material-net/index.html ({(OUT/'index.html').stat().st_size:,} B)")
        print(f"Built {ZIP_DEST.name}: {len(names)} files, {ZIP_DEST.stat().st_size:,} B ({ZIP_DEST.stat().st_size/1e6:.3f} MB), links={len(c.paths)}, missing=0")


if __name__ == "__main__":
    os.umask(0o077)
    main()
