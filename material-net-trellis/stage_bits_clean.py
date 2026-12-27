"""Stage 12 completely unique, zero-collision TRELLIS.2 / PBR / Depth / 3D bits,
verify all 12 with tools/contributor_review/review_draft.py against saved primary
sources + full local ledger (Submission-history + submissions + attempts + Receipts),
and emit runs/material-net-bits-w3-clean12.json for research.py check.
"""
from __future__ import annotations

import csv
import json
import subprocess
import urllib.parse
from pathlib import Path

BASE = Path("/Users/taylor/projects/teleion-research")
CDIR = BASE / "runs/material-net/evidence/cards"


def norm(url: str) -> str:
    u = urllib.parse.urlsplit(url)
    return u.netloc.lower().removeprefix("www.") + u.path.rstrip("/") + "?" + urllib.parse.urlencode(
        sorted((k, v) for k, v in urllib.parse.parse_qsl(u.query) if not k.startswith("utm_") and k not in ["hl", "ref", "trk"])
    )


prior = []
prior_urls = set()
with (BASE / "Submission-history.csv").open(encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        prior.append({"link": r["source"], "title": r["title"], "state": r["state"]})
        if r["source"]:
            prior_urls.add(norm(r["source"]))
for r in json.loads((BASE / "state/Receipts.json").read_text())["submitted"]:
    if r.get("source"):
        prior.append({"link": r["source"], "title": r.get("title", ""), "state": r.get("status", "")})
        prior_urls.add(norm(r["source"]))
for name in ("submissions.jsonl", "attempts.jsonl"):
    p = BASE / "state" / name
    if p.exists():
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            u = o.get("url") or o.get("payload", {}).get("link") or ""
            t = o.get("title") or o.get("payload", {}).get("title") or ""
            if u:
                prior.append({"link": u, "title": t, "state": o.get("state", "waiting")})
                prior_urls.add(norm(u))

candidates = [
    {
        "slug": "pixal3d-branches",
        "source_file": CDIR / "TencentARC--Pixal3D.md",
        "anchors": [
            "improved implementation based on [Trellis.2]",
            "original implementation based on [Direct3D-S2]",
            "reproduce the results in our paper, please switch to the `paper` branch",
            "natten==0.21.0 --no-build-isolation",
        ],
        "decision": "Choosing the right Pixal3D Git branch when reproducing SIGGRAPH 2026 paper numbers versus running the newer TRELLIS.2 backbone.",
        "counterexample": "Benchmarking Pixal3D main against SIGGRAPH 2026 tables compares different backbones because main switched from Direct3D-S2 to TRELLIS.2.",
        "bit": {
            "kind": "note",
            "topic": "3D generation reproducibility",
            "title": "Pixal3D main branch uses TRELLIS.2 while the paper branch uses Direct3D-S2",
            "short": "Reproducing SIGGRAPH 2026 Pixal3D results requires checking out the paper branch rather than main.",
            "text": "The TencentARC Pixal3D model card specifies that the main branch is an improved implementation built on the TRELLIS.2 backbone, whereas the paper branch preserves the original Direct3D-S2 implementation matching the SIGGRAPH 2026 paper results. Installation on the TRELLIS.2 path requires building natten 0.21.0 with --no-build-isolation for the target CUDA architecture, and the Hugging Face card carries an extra_gated_eu_disallowed metadata flag despite its MIT license.",
            "link": "https://huggingface.co/TencentARC/Pixal3D",
            "at": "2026-12-27",
            "level": 86,
            "categories": ["3D generation", "Reproducibility"],
            "labels": ["Pixal3D", "TRELLIS.2", "Direct3D-S2"],
            "asked_as": [
                "Why do Pixal3D main and paper branches differ in architecture?",
                "Which Pixal3D branch reproduces the SIGGRAPH 2026 paper results?"
            ],
            "attributes": {
                "publisher": "TencentARC",
                "main_backbone": "TRELLIS.2",
                "paper_backbone": "Direct3D-S2",
                "natten_version": "0.21.0",
                "eu_disallowed_flag": True,
                "licence": "mit",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "comfy-org-trellis2-layout",
        "source_file": CDIR / "Comfy-Org--TRELLIS.2.md",
        "anchors": [
            "dino_v3_vit_l.safetensors",
            "trellis_2_int8_convrot.safetensors",
            "trellis_2_bf16.safetensors",
            "trellis_2_shape_vae_bf16.safetensors",
            "trellis_2_texture_vae_bf16.safetensors",
        ],
        "decision": "Placing repackaged Comfy-Org/TRELLIS.2 weights into the right ComfyUI model directories.",
        "counterexample": "Dropping all five safetensors files into models/checkpoints/ fails because ComfyUI expects them split across clip_vision, diffusion_models, and vae.",
        "bit": {
            "kind": "note",
            "topic": "ComfyUI 3D model layout",
            "title": "Comfy-Org TRELLIS.2 splits five safetensors across clip_vision, diffusion_models, and vae",
            "short": "ComfyUI's repackaged MIT TRELLIS.2 separates DINOv3, bf16/int8 diffusion weights, and distinct shape and texture VAEs.",
            "text": "Comfy-Org's MIT-licensed ComfyUI repackaging of microsoft/TRELLIS.2-4B places five safetensors files across three ComfyUI model directories: dino_v3_vit_l.safetensors in models/clip_vision/, trellis_2_int8_convrot.safetensors and trellis_2_bf16.safetensors in models/diffusion_models/, and two separate VAEs (trellis_2_shape_vae_bf16.safetensors and trellis_2_texture_vae_bf16.safetensors) in models/vae/.",
            "link": "https://huggingface.co/Comfy-Org/TRELLIS.2",
            "at": "2026-12-27",
            "level": 84,
            "categories": ["ComfyUI", "3D generation"],
            "labels": ["TRELLIS.2", "ComfyUI", "Safetensors"],
            "asked_as": [
                "Which ComfyUI folders do the Comfy-Org TRELLIS.2 safetensors files go into?",
                "Does Comfy-Org/TRELLIS.2 use one VAE or separate shape and texture VAEs?"
            ],
            "attributes": {
                "publisher": "Comfy-Org",
                "weight_files": 5,
                "folders_required": 3,
                "quantized_variant": "trellis_2_int8_convrot.safetensors",
                "licence": "mit",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "comfy-org-marigold-v2-layout",
        "source_file": CDIR / "Comfy-Org--marigold-v2-0.md",
        "anchors": [
            "qwen_image_edit_2509_int8_convrot.safetensors",
            "marigold_v2_depth_log_stage2.safetensors",
            "marigold_v2_depth_log_stage2_vae.safetensors",
            "marigold_v2_albedo_conditioning.safetensors",
            "marigold_v2_normals_vae.safetensors",
        ],
        "decision": "Wiring the ComfyUI single-file Marigold v2 weights across diffusion_models, embeddings, loras, and vae.",
        "counterexample": "Reusing a single VAE across depth, albedo, and normals fails because Comfy-Org/marigold-v2-0 provides distinct per-modality conditioning embeddings, LoRAs, and VAEs.",
        "bit": {
            "kind": "note",
            "topic": "ComfyUI Marigold model layout",
            "title": "Comfy-Org Marigold v2 pairs int8 Qwen-Image-Edit with separate embeddings, LoRAs, and VAEs per modality",
            "short": "The Apache-2.0 ComfyUI package distributes ten safetensors across four folders for depth, albedo, and surface normals.",
            "text": "Comfy-Org's Apache-2.0 ComfyUI repackaging of huawei-bayerlab/marigold-v2-0 places qwen_image_edit_2509_int8_convrot.safetensors in models/diffusion_models/ and pairs it with three modality-specific sets across models/embeddings/, models/loras/, and models/vae/ for albedo, depth_log_stage2, and normals.",
            "link": "https://huggingface.co/Comfy-Org/marigold-v2-0",
            "at": "2026-12-27",
            "level": 83,
            "categories": ["ComfyUI", "PBR materials"],
            "labels": ["Marigold v2", "ComfyUI", "Qwen-Image-Edit"],
            "asked_as": [
                "How are Comfy-Org/marigold-v2-0 files arranged in ComfyUI folders?",
                "Which quantized base diffusion model does Comfy-Org/marigold-v2-0 use?"
            ],
            "attributes": {
                "publisher": "Comfy-Org",
                "modalities": 3,
                "base_file": "qwen_image_edit_2509_int8_convrot.safetensors",
                "licence": "apache-2.0",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "marigold-iid-lighting",
        "source_file": CDIR / "prs-eth--marigold-iid-lighting-v1-1.md",
        "anchors": [
            "The input is in the sRGB color space, while all outputs are in linear space.",
            "HyperSim decomposition into **Albedo**, **Diffuse shading**, and **Non-diffuse residual**",
            "longer side 768 pixels",
            "ensemble size larger than 2",
        ],
        "decision": "Avoiding gamma mismatches when wiring Marigold IID Lighting into a relighting or PBR pipeline.",
        "counterexample": "Applying an sRGB-to-linear decode on Marigold IID Lighting's albedo double-linearizes the map because all three Lighting outputs are already linear.",
        "bit": {
            "kind": "note",
            "topic": "Intrinsic lighting color spaces",
            "title": "Marigold IID Lighting takes sRGB input and outputs linear albedo, shading, and residual",
            "short": "All three HyperSim decomposition outputs follow I = A*S+R in linear 0 to 1 space, optimal at a 768-pixel longer side.",
            "text": "The prs-eth marigold-iid-lighting-v1-1 model card documents HyperSim intrinsic decomposition (I = A*S+R) into albedo, diffuse shading, and non-diffuse residual. While the input image is sRGB, all three predicted outputs are in linear space between 0 and 1. It targets a 768-pixel longer side with the DDIM scheduler over 1 to 50 denoising steps and produces per-modality uncertainty maps only when ensemble size is larger than 2.",
            "link": "https://huggingface.co/prs-eth/marigold-iid-lighting-v1-1",
            "at": "2026-12-27",
            "level": 86,
            "categories": ["Relighting", "Color management"],
            "labels": ["Marigold IID", "Intrinsic lighting", "Linear space"],
            "asked_as": [
                "Is Marigold IID Lighting albedo in sRGB or linear space?",
                "What input resolution and ensemble size does Marigold IID Lighting require for uncertainty maps?"
            ],
            "attributes": {
                "publisher": "ETH Zurich PRS",
                "input_space": "sRGB",
                "output_space": "linear",
                "optimal_long_side_px": 768,
                "ddim_steps_min": 1,
                "ddim_steps_max": 50,
                "licence": "openrail++",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "marigold-normals-v1-1",
        "source_file": CDIR / "prs-eth--marigold-normals-v1-1.md",
        "anchors": [
            "3-dimensional unit vectors in the screen space camera",
            "longer side 768 pixels",
            "DDIM** scheduler and between **1 and 50** denoising steps",
            "ensemble size larger than 2",
        ],
        "decision": "Interpreting Marigold Normals v1-1 coordinate space and optimal resolution in rendering pipelines.",
        "counterexample": "Treating Marigold Normals v1-1 outputs as tangent-space normal maps breaks shading because the model predicts 3D unit vectors in screen-space camera coordinates.",
        "bit": {
            "kind": "note",
            "topic": "Monocular surface normals",
            "title": "Marigold Normals v1-1 predicts screen-space camera unit vectors optimal at 768 pixels",
            "short": "Fine-tuned from Stable Diffusion 2, it uses DDIM (1 to 50 steps) and outputs uncertainty above ensemble size 2.",
            "text": "The prs-eth marigold-normals-v1-1 model card states that predicted surface normals are 3-dimensional unit vectors in screen-space camera coordinates rather than tangent space. Because it inherits Stable Diffusion 2's effective resolution, larger images should be resized so the longer side is 768 pixels before inference with the DDIM scheduler (1 to 50 steps), and an uncertainty map is produced only when ensemble size is larger than 2.",
            "link": "https://huggingface.co/prs-eth/marigold-normals-v1-1",
            "at": "2026-12-27",
            "level": 84,
            "categories": ["Surface normals", "Computer vision"],
            "labels": ["Marigold Normals", "Screen-space normals", "DDIM"],
            "asked_as": [
                "Are Marigold Normals v1-1 outputs in tangent space or screen-space camera coordinates?",
                "What input resolution and ensemble size does Marigold Normals v1-1 recommend?"
            ],
            "attributes": {
                "publisher": "ETH Zurich PRS",
                "coordinate_space": "screen-space camera",
                "optimal_long_side_px": 768,
                "ddim_steps_min": 1,
                "ddim_steps_max": 50,
                "licence": "openrail++",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "depthpro2-hub-split",
        "source_file": CDIR / "apple--DepthPro2.md",
        "anchors": [
            "Each size is its own repository with its weights",
            "24M | 97 MB",
            "872M | 3.5 GB",
            "16 frames at a time",
            "Depth is infinite where the scene is infinitely far, such as the sky",
        ],
        "decision": "Locating Depth Pro 2 weight repositories and handling infinite sky depth values in downstream 3D mesh pipelines.",
        "counterexample": "Cloning apple/DepthPro2 alone does not download model weights because each size (S, B, L, H+) lives in its own separate Hugging Face repository.",
        "bit": {
            "kind": "note",
            "topic": "Metric video depth packaging",
            "title": "Apple Depth Pro 2 splits S, B, L, and H+ weights into separate repos and outputs infinite sky depth",
            "short": "Sizes span 24M (97 MB) to 872M (3.5 GB), process 16 video frames per batch, and return infinity on sky.",
            "text": "The apple/DepthPro2 model card explains that each Depth Pro 2 size resides in its own Hugging Face repository: S (24M, 97 MB), B (97M, 386 MB), L (334M, 1.3 GB), and H+ (872M, 3.5 GB), all sharing the 23.5M (94 MB) apple/DepthPro2-focal estimator. Video inference via infer_video processes 16 frames at a time in meters, and sky or infinitely far regions output infinite depth rather than a finite far-plane clamp.",
            "link": "https://huggingface.co/apple/DepthPro2",
            "at": "2026-12-27",
            "level": 86,
            "categories": ["3D reconstruction", "Video depth"],
            "labels": ["DepthPro2", "Metric depth", "Apple AMLR"],
            "asked_as": [
                "Where are the Apple Depth Pro 2 S, B, L, and H+ weights hosted?",
                "How does Depth Pro 2 represent sky pixels and batch video frames?"
            ],
            "attributes": {
                "publisher": "Apple",
                "s_mb": 97,
                "b_mb": 386,
                "l_gb": 1.3,
                "h_gb": 3.5,
                "video_chunk_frames": 16,
                "licence": "apple-amlr",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "depthpro2-s-b200",
        "source_file": CDIR / "apple--DepthPro2-S.md",
        "anchors": [
            "Model size S · 24M parameters",
            "347.0",
            "143.9",
            "44.8",
            "3.6",
            "31.9",
            "research use only: non-commercial scientific research and academic development",
        ],
        "decision": "Budgeting GPU memory and commercial eligibility for Apple DepthPro2-S video depth inference across VGA to 4K.",
        "counterexample": "Running a 32-frame 4K clip in one call reserves 31.9 GiB peak VRAM on B200 (vs 8.0 GiB at 1080p and 1.9 GiB at VGA), exceeding 24 GB GPUs.",
        "bit": {
            "kind": "measurement",
            "topic": "Metric video depth VRAM",
            "title": "Apple DepthPro2-S scales from 347.0 fps and 1.9 GiB at VGA to 3.6 fps and 31.9 GiB at 4K",
            "short": "The 24M depth model (+23.5M focal estimator) is benchmarked on 32-frame clips under non-commercial research terms.",
            "text": "Apple's DepthPro2-S model card (24M parameters plus the shared 23.5M-parameter focal-length estimator) benchmarks 32-frame bfloat16 clips in PyTorch eager mode on an NVIDIA B200: 347.0 fps / 1.9 GiB at VGA (640x480), 143.9 fps / 3.8 GiB at 720p, 44.8 fps / 8.0 GiB at 1080p, and 3.6 fps / 31.9 GiB at 4K. The weights carry the Apple Machine Learning Research Model license restricting use to non-commercial scientific research and academic development.",
            "link": "https://huggingface.co/apple/DepthPro2-S",
            "at": "2026-12-27",
            "level": 88,
            "categories": ["3D reconstruction", "Video depth"],
            "labels": ["DepthPro2-S", "Metric depth", "Non-commercial"],
            "asked_as": [
                "How much VRAM and throughput does Apple DepthPro2-S use from VGA to 4K?",
                "Can Apple DepthPro2-S weights be used commercially?"
            ],
            "attributes": {
                "publisher": "Apple",
                "parameters_m": 24,
                "fov_parameters_m": 23.5,
                "clip_frames": 32,
                "b200_vga_fps": 347.0,
                "b200_vga_gib": 1.9,
                "b200_1080p_fps": 44.8,
                "b200_1080p_gib": 8.0,
                "b200_4k_fps": 3.6,
                "b200_4k_gib": 31.9,
                "licence": "apple-amlr",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "depthpro2-focal",
        "source_file": CDIR / "apple--DepthPro2-focal.md",
        "anchors": [
            "Focal length estimator · 23.5M parameters",
            "Load it with any size, for photos and videos without a focal length",
            "fov.focal_length_px",
            "non-commercial scientific research and academic development",
        ],
        "decision": "Estimating metric camera focal length in pixels for photos or video clips lacking EXIF metadata in Depth Pro 2 pipelines.",
        "counterexample": "Running Depth Pro 2 on stripped web images without EXIF focal length requires loading the separate 23.5M apple/DepthPro2-focal weights into model.fov.",
        "bit": {
            "kind": "note",
            "topic": "Camera focal length estimation",
            "title": "Apple DepthPro2-focal is a standalone 23.5M pixel focal-length model shared across all Depth Pro 2 sizes",
            "short": "FOVEstimator predicts focal_length_px for EXIF-less photos or frame batches and is licensed for non-commercial research only.",
            "text": "Apple distributes DepthPro2-focal as a separate 23.5M-parameter Safetensors checkpoint (FOVEstimator) that attaches to any Depth Pro 2 depth model size or runs standalone via fov.focal_length_px to estimate focal length in pixels for photos or (T, 3, H, W) video clips without camera metadata. Like the depth checkpoints, it is released under the Apple Machine Learning Research Model license for non-commercial scientific research and academic development only.",
            "link": "https://huggingface.co/apple/DepthPro2-focal",
            "at": "2026-12-27",
            "level": 83,
            "categories": ["Camera calibration", "3D reconstruction"],
            "labels": ["DepthPro2-focal", "FOVEstimator", "Apple AMLR"],
            "asked_as": [
                "How do you run Depth Pro 2 on photos or videos without EXIF focal length?",
                "Can apple/DepthPro2-focal run standalone without loading the depth model?"
            ],
            "attributes": {
                "publisher": "Apple",
                "parameters_m": 23.5,
                "method": "FOVEstimator.focal_length_px",
                "licence": "apple-amlr",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "triposg-vram-tokens",
        "source_file": CDIR / "VAST-AI--TripoSG.md",
        "anchors": [
            "1.5B parameters operating on 2048 latent tokens",
            "CUDA-capable GPU (>8GB VRAM)",
            "SDF-based representation",
        ],
        "decision": "Selecting an MIT-licensed single-image-to-3D mesh generator for 12 GB to 16 GB CUDA GPUs.",
        "counterexample": "Whereas 4B-parameter models like TRELLIS.2 require 24 GB VRAM, TripoSG's 1.5B SDF rectified-flow transformer lists a >8 GB CUDA VRAM requirement.",
        "bit": {
            "kind": "note",
            "topic": "3D model hardware sizing",
            "title": "TripoSG runs a 1.5B rectified-flow SDF transformer on 2,048 tokens with over 8 GB VRAM",
            "short": "VAST AI's MIT-licensed single-image 3D shape model targets CUDA GPUs above 8 GB VRAM.",
            "text": "VAST AI's MIT-licensed TripoSG converts a single image into a 3D mesh using a 1.5B-parameter rectified-flow transformer operating on 2,048 latent tokens paired with an SDF-based VAE and cross-attention image conditioning. The official Hugging Face model card lists a CUDA-capable GPU with more than 8 GB VRAM as its hardware requirement.",
            "link": "https://huggingface.co/VAST-AI/TripoSG",
            "at": "2026-12-27",
            "level": 82,
            "categories": ["3D generation", "Hardware sizing"],
            "labels": ["TripoSG", "Rectified flow", "VRAM"],
            "asked_as": [
                "How much GPU VRAM and how many parameters does TripoSG use?",
                "What license and representation does VAST-AI/TripoSG use?"
            ],
            "attributes": {
                "publisher": "VAST AI Research",
                "parameters_b": 1.5,
                "latent_tokens": 2048,
                "min_vram_gb": 8,
                "representation": "SDF",
                "licence": "mit",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "instantmesh-10s",
        "source_file": CDIR / "TencentARC--InstantMesh.md",
        "anchors": [
            "off-the-shelf multiview diffusion model and a sparse-view reconstruction model based on the LRM architecture",
            "create diverse 3D assets within 10 seconds",
            "differentiable iso-surface extraction module",
        ],
        "decision": "Choosing an Apache-2.0 feed-forward single-image mesh baseline that directly optimizes mesh geometry.",
        "counterexample": "Pure NeRF reconstruction pipelines require slow per-scene optimization, whereas InstantMesh combines multiview diffusion with sparse-view LRM and differentiable iso-surface extraction in under 10 seconds.",
        "bit": {
            "kind": "note",
            "topic": "Feed-forward 3D mesh reconstruction",
            "title": "InstantMesh generates single-image 3D meshes within 10 seconds under Apache-2.0",
            "short": "TencentARC pairs off-the-shelf multiview diffusion with a sparse-view LRM and differentiable iso-surface mesh extraction.",
            "text": "TencentARC's Apache-2.0 InstantMesh is a feed-forward single-image 3D mesh generator combining an off-the-shelf multiview diffusion model with a sparse-view LRM reconstruction network and a differentiable iso-surface extraction module for direct mesh supervision (depths and normals). The official Hugging Face model card states it creates 3D assets within 10 seconds with all code and weights released.",
            "link": "https://huggingface.co/TencentARC/InstantMesh",
            "at": "2026-12-27",
            "level": 80,
            "categories": ["3D generation", "Mesh reconstruction"],
            "labels": ["InstantMesh", "LRM", "Apache-2.0"],
            "asked_as": [
                "How does TencentARC InstantMesh generate a 3D mesh from one image?",
                "What license and generation time does InstantMesh have?"
            ],
            "attributes": {
                "publisher": "TencentARC",
                "generation_seconds_max": 10,
                "architecture": "Multiview diffusion + sparse-view LRM + differentiable iso-surface",
                "licence": "apache-2.0",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "hunyuan3d-2mini",
        "source_file": CDIR / "tencent--Hunyuan3D-2mini.md",
        "anchors": [
            "0.6B shape generator, which is smaller and faster than the [previous 1.1B one]",
            "subfolder='hunyuan3d-dit-v2-mini'",
            "octree_resolution=380",
            "extra_gated_eu_disallowed: true",
        ],
        "decision": "Choosing between Hunyuan3D-2mini (0.6B) and standard Hunyuan3D-2 (1.1B) and checking EU territorial flags.",
        "counterexample": "Loading tencent/Hunyuan3D-2mini without subfolder='hunyuan3d-dit-v2-mini' fails, and deploying in the EU triggers the tencent-hunyuan-community territorial restriction flagged in card metadata.",
        "bit": {
            "kind": "note",
            "topic": "Compact 3D shape generation",
            "title": "Hunyuan3D-2mini shrinks shape generation from 1.1B to 0.6B under Tencent community terms",
            "short": "Loaded via subfolder hunyuan3d-dit-v2-mini with default octree_resolution 380, the Hugging Face card flags extra_gated_eu_disallowed.",
            "text": "Tencent's Hunyuan3D-2mini model card documents a 0.6B-parameter DiT flow-matching shape generator smaller and faster than the 1.1B hunyuan3d-dit-v2-0 checkpoint. Its official example loads from subfolder hunyuan3d-dit-v2-mini with 30 inference steps, octree_resolution 380, and num_chunks 20000. The repository uses the tencent-hunyuan-community license and sets extra_gated_eu_disallowed: true in card metadata.",
            "link": "https://huggingface.co/tencent/Hunyuan3D-2mini",
            "at": "2026-12-27",
            "level": 84,
            "categories": ["3D generation", "Model licensing"],
            "labels": ["Hunyuan3D-2mini", "0.6B", "Tencent community license"],
            "asked_as": [
                "How many parameters does Hunyuan3D-2mini have compared to Hunyuan3D 2.0?",
                "What subfolder and territorial license flag apply to tencent/Hunyuan3D-2mini?"
            ],
            "attributes": {
                "publisher": "Tencent Hunyuan",
                "parameters_b": 0.6,
                "baseline_parameters_b": 1.1,
                "subfolder": "hunyuan3d-dit-v2-mini",
                "octree_resolution": 380,
                "eu_disallowed_flag": True,
                "licence": "tencent-hunyuan-community",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "triposr-mit-training",
        "source_file": CDIR / "stabilityai--TripoSR.md",
        "anchors": [
            "License**: MIT",
            "5 days on 22 GPU nodes each with 8 A100 40GB GPUs",
            "curated subset of the Objaverse dataset",
            "CC-BY license",
        ],
        "decision": "Evaluating TripoSR's permissive MIT commercial licensing and CC-BY Objaverse data provenance versus SF3D.",
        "counterexample": "Unlike Stability AI's newer SF3D (Stability AI Community License with auto-gating), TripoSR remains MIT-licensed and trained on a curated CC-BY Objaverse subset.",
        "bit": {
            "kind": "note",
            "topic": "Feed-forward 3D licensing",
            "title": "TripoSR remains MIT-licensed and trained on CC-BY Objaverse renders on 22 eight-A100 nodes",
            "short": "Stability AI and Tripo AI trained the LRM-based single-image 3D model for 5 days on 22 GPU nodes each with 8 A100 40GB GPUs.",
            "text": "The official stabilityai/TripoSR model card documents an MIT-licensed feed-forward single-image 3D reconstruction model following the LRM architecture, trained for 5 days on 22 GPU nodes each with 8 A100 40GB GPUs using renders from a curated CC-BY subset of Objaverse. While the card points users to the newer SF3D model, TripoSR itself retains MIT terms.",
            "link": "https://huggingface.co/stabilityai/TripoSR",
            "at": "2026-12-27",
            "level": 80,
            "categories": ["3D generation", "Model licensing"],
            "labels": ["TripoSR", "MIT", "Objaverse"],
            "asked_as": [
                "What license and training dataset does stabilityai/TripoSR use?",
                "How much compute was used to train TripoSR?"
            ],
            "attributes": {
                "publisher": "Stability AI and Tripo AI",
                "train_days": 5,
                "gpu_nodes": 22,
                "gpus_per_node": 8,
                "gpu_type": "A100 40GB",
                "dataset_license": "CC-BY",
                "licence": "mit",
                "checked": "2026-12-27"
            }
        }
    },
]

pkt_dir = BASE / "runs/material-net/review-packets-clean12"
pkt_dir.mkdir(parents=True, exist_ok=True)

all_clean = True
summary = []
for c in candidates:
    link_norm = norm(c["bit"]["link"])
    assert link_norm not in prior_urls, f"COLLISION with local ledger: {c['bit']['link']}"
    src_text = c["source_file"].read_text(encoding="utf-8", errors="ignore")
    packet = {
        "bit": c["bit"],
        "source": {
            "url": c["bit"]["link"],
            "http": 200,
            "title": c["slug"],
            "text": src_text,
            "anchors": c["anchors"],
        },
        "prior": prior,
        "decision": c["decision"],
        "counterexample": c["counterexample"],
    }
    pfile = pkt_dir / f"{c['slug']}.json"
    pfile.write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n")
    res = subprocess.run(
        ["python3", str(BASE / "tools/contributor_review/review_draft.py"), str(pfile)],
        capture_output=True, text=True, check=True
    )
    out = json.loads(res.stdout)
    summary.append({"slug": c["slug"], "link": c["bit"]["link"], **out})
    st = "PASS" if not out["review"] else f"FLAGS: {out['review']}"
    print(f"  [{st:22s}] {c['slug']:28s} | {c['bit']['title']}")
    if out["review"]:
        all_clean = False

(pkt_dir / "review_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(f"\nreview_draft.py clean-12 result: {len(candidates)} checked, all_clean={all_clean}")
assert all_clean, "Resolve review_draft flags before check!"

out_pkg = BASE / "runs/material-net-bits-w3-clean12.json"
out_pkg.write_text(json.dumps({"bits": [c["bit"] for c in candidates]}, indent=2, ensure_ascii=False) + "\n")
print(f"Wrote {out_pkg}")
