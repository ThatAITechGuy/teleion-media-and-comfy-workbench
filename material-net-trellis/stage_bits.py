"""Build 14 verified TRELLIS.2 / PBR / 3D-binary Intel bit candidates,
run tools/contributor_review/review_draft.py on every single one against
its saved primary public source text and full Submission-history.csv,
and stage Batch 1 (8 bits) and Batch 2 (6 bits) for research.py check.
"""
from __future__ import annotations

import csv
import json
import subprocess
from pathlib import Path

BASE = Path("/Users/taylor/projects/teleion-research")
CDIR = BASE / "runs/material-net/evidence/cards"
UDIR = BASE / "runs/material-net/evidence/upstreams"
TRAIL = json.loads((BASE / "runs/material-net/evidence/trailing-4-upstreams.json").read_text())
MESH_UP = {r["name"]: r["sha"] for r in json.loads((BASE / "portfolio/private/data/meshRuntime-upstreams.json").read_text())}
MORE_UP = {r["name"]: r["sha"] for r in json.loads((BASE / "portfolio/private/data/moreModelRuntime-upstreams.json").read_text())}

VOYAGER_SHA = TRAIL["voyager-so/voyager-trellis"]["head_sha"]
ULTRATEX_SHA = MESH_UP["yiboz2001/UltraTex"]
NORMALCRAFTER_SHA = MORE_UP["Binyr/NormalCrafter"]

# Ensure UltraTex and NormalCrafter READMEs are cached locally for exact review_draft.py verification
import urllib.request
for repo, sha, fname in [
    ("yiboz2001/UltraTex", ULTRATEX_SHA, "yiboz2001--UltraTex.md"),
    ("Binyr/NormalCrafter", NORMALCRAFTER_SHA, "Binyr--NormalCrafter.md"),
]:
    fp = UDIR / fname
    if not fp.exists():
        url = f"https://raw.githubusercontent.com/{repo}/{sha}/README.md"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "teleion-research/1.0"}), timeout=15) as r:
            fp.write_text(r.read().decode("utf-8", errors="ignore"))

# Load all 232 prior submissions for review_draft.py duplicate/refusal check
prior = []
with (BASE / "Submission-history.csv").open(encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        prior.append({"link": r["source"], "title": r["title"], "state": r["state"]})

candidates = [
    {
        "slug": "depthpro2-coreml",
        "source_file": CDIR / "apple--DepthPro2-coreml.md",
        "anchors": [
            "S needs about 1.5 GB at 854x480 and 5 GB at 1280x720; L about 4 GB and 18 GB",
            "Requires Apple silicon and macOS 15 or later",
            "temporal window of 4 frames",
        ],
        "decision": "Whether a 16 GB Apple Silicon Mac can run Depth Pro 2 CoreML S or L models at 1280x720 video resolution.",
        "counterexample": "Running Depth Pro 2 S at the default 854x480 resolution uses about 1.5 GB instead of 5 GB, fitting easily inside 16 GB.",
        "bit": {
            "kind": "measurement",
            "topic": "Apple Silicon CoreML depth memory",
            "title": "Depth Pro 2 CoreML memory rises from 4 GB to 18 GB on L at 1280x720",
            "short": "Apple's CoreML depth packages require Apple silicon and macOS 15 or later, and RAM climbs steeply with frame size.",
            "text": "The official Depth Pro 2 CoreML model card states that package memory grows quickly with input size: the 51 MB S package needs about 1.5 GB at 854x480 and 5 GB at 1280x720, while the 891 MB L package needs about 4 GB at 854x480 and 18 GB at 1280x720. On a 16 GB Mac, Apple advises using S or B or keeping the default 854x480 size. All w4 packages carry a 4-frame temporal state requiring a new MLModel state per video and require Apple silicon on macOS 15 or later.",
            "link": "https://huggingface.co/apple/DepthPro2-coreml",
            "at": "2026-12-27",
            "level": 85,
            "categories": ["3D reconstruction", "On-device ML"],
            "labels": ["DepthPro2", "CoreML", "Apple silicon"],
            "asked_as": [
                "How much RAM does Depth Pro 2 CoreML need on a 16 GB Mac at 720p?",
                "What macOS version and state reset does Depth Pro 2 CoreML require?"
            ],
            "attributes": {
                "publisher": "Apple",
                "s_package_mb": 51,
                "l_package_mb": 891,
                "s_ram_854x480_gb": 1.5,
                "s_ram_1280x720_gb": 5,
                "l_ram_854x480_gb": 4,
                "l_ram_1280x720_gb": 18,
                "temporal_window_frames": 4,
                "min_macos": 15,
                "license": "apple-amlr",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "marigold-v2-vram",
        "source_file": CDIR / "huawei-bayerlab--marigold-v2-0.md",
        "anchors": [
            "Inference needs about 17 GB of GPU memory at 1024",
            "29 GB at 2048",
            "Outputs are affine-invariant",
            "predicts geometry behind glass",
        ],
        "decision": "Selecting GPU VRAM tier and metric-vs-affine post-processing for Marigold V2 monocular depth estimation.",
        "counterexample": "Running at 1024x1024 fits on a 24 GB GPU (~17 GB), whereas 2048x2048 needs a 32 GB GPU (~29 GB).",
        "bit": {
            "kind": "note",
            "topic": "Monocular depth VRAM and scale",
            "title": "Marigold V2 needs 17 GB VRAM at 1024 or 29 GB at 2048 and outputs affine depth",
            "short": "A 24 GB GPU covers 1024-square Marigold V2 inference while 2048-square requires a 32 GB card; depth outputs are affine-invariant.",
            "text": "The official Marigold V2 model card states that inference needs about 17 GB of GPU memory at 1024x1024 and 29 GB at 2048x2048, so a 24 GB card covers 1024 and 2048 needs 32 GB. Its depth outputs are affine-invariant, meaning depth is predicted up to an unknown scale and shift per image rather than direct meters. The repository also separates see-through Log-layered and Disparity-layered checkpoints trained on layer 8 of LayeredDepth-Syn to predict geometry behind glass.",
            "link": "https://huggingface.co/huawei-bayerlab/marigold-v2-0",
            "at": "2026-12-27",
            "level": 84,
            "categories": ["3D reconstruction", "Computer vision"],
            "labels": ["Marigold V2", "Depth estimation", "VRAM"],
            "asked_as": [
                "How much VRAM does Marigold V2 need at 1024 vs 2048?",
                "Does Marigold V2 output metric depth or affine-invariant depth?"
            ],
            "attributes": {
                "publisher": "Huawei Bayer Lab",
                "vram_1024_gb": 17,
                "vram_2048_gb": 29,
                "card_1024_gb": 24,
                "card_2048_gb": 32,
                "depth_type": "affine-invariant",
                "license": "apache-2.0",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "comfy-tatami-pbr",
        "source_file": CDIR / "Comfy-Org--Comfy-Tatami.md",
        "anchors": [
            "set of five LoRAs, one per map",
            "3,543 Quixel Megascans materials and 2,869 MatSynth materials",
            "marigold_v2_depth_log_stage2_vae.safetensors",
            "marigold_v2_albedo_vae.safetensors",
        ],
        "decision": "Wiring the correct VAE and conditioning tensor for each of the five Comfy Tatami PBR map LoRAs.",
        "counterexample": "Pairing roughness or basecolor with the depth VAE breaks output scaling because Comfy Tatami trains AO and height on depth VAE while basecolor and roughness use albedo VAE.",
        "bit": {
            "kind": "note",
            "topic": "ComfyUI PBR material extraction",
            "title": "Comfy Tatami PBR LoRAs require pairing each map with its base Marigold v2 VAE",
            "short": "AO and height use the Marigold v2 depth VAE and conditioning; basecolor and roughness use albedo; normal uses normals.",
            "text": "Comfy Tatami extracts five PBR material maps from a texture image using five separate rank 128 LoRAs on Qwen-Image-Edit-2509 trained on 3,543 Quixel Megascans and 2,869 MatSynth materials at random 1024px crops of 2048px renders. Each LoRA must pair with the conditioning embedding and VAE of its base Marigold v2 task: AO and height use marigold_v2_depth_conditioning and marigold_v2_depth_log_stage2_vae, basecolor and roughness use marigold_v2_albedo_conditioning and marigold_v2_albedo_vae, and normal uses marigold_v2_normals_conditioning and marigold_v2_normals_vae.",
            "link": "https://huggingface.co/Comfy-Org/Comfy-Tatami",
            "at": "2026-12-27",
            "level": 86,
            "categories": ["PBR materials", "ComfyUI"],
            "labels": ["Comfy Tatami", "Marigold v2", "PBR maps"],
            "asked_as": [
                "Which VAE and conditioning files do Comfy Tatami AO, height, and roughness LoRAs need?",
                "What dataset and LoRA rank was Comfy Tatami trained with?"
            ],
            "attributes": {
                "publisher": "Comfy-Org",
                "lora_count": 5,
                "lora_rank": 128,
                "megascans_materials": 3543,
                "matsynth_materials": 2869,
                "crop_px": 1024,
                "license": "apache-2.0",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "voyager-trellis-vram",
        "source_file": UDIR / "voyager-so--voyager-trellis.md",
        "anchors": [
            "All models resident: ~18 GB peak (24 GB cards). `--low-vram`: ~3 GB peak, slower.",
            "Each CLI call loads the weights (~1-2 min)",
            "Textured GLBs target **700,000 triangles** with 2048",
            "DINOv3 is gated",
        ],
        "decision": "Choosing between default vs --low-vram mode and CLI vs Python API when running voyager-trellis locally.",
        "counterexample": "Calling the CLI inside a shell loop pays a 1 to 2 minute weight-loading penalty per asset, whereas keeping one Python process avoids repeated reloads.",
        "bit": {
            "kind": "note",
            "topic": "TRELLIS.2 local inference budgeting",
            "title": "voyager-trellis low-VRAM mode drops peak memory from 18 GB to 3 GB and needs gated DINOv3",
            "short": "Keeping models resident peaks near 18 GB VRAM; --low-vram peaks near 3 GB, and each CLI invocation reloads weights for 1 to 2 minutes.",
            "text": "The voyager-trellis repository documents peak NVIDIA GPU memory of about 18 GB (targeted at 24 GB cards) with all models resident versus about 3 GB peak when passing --low-vram at slower speed. Textured GLB exports target 700,000 triangles with 2048-square textures (or --target-tris 50000 for low-poly previews). Because each CLI invocation spends about 1 to 2 minutes loading weights, batch generation should use the Python API in one process, and DINOv3 requires accepting Meta's gated license.",
            "link": f"https://github.com/voyager-so/voyager-trellis/blob/{VOYAGER_SHA}/README.md",
            "at": "2026-12-27",
            "level": 85,
            "categories": ["3D generation", "TRELLIS.2"],
            "labels": ["voyager-trellis", "TRELLIS.2", "VRAM"],
            "asked_as": [
                "How much GPU VRAM does voyager-trellis need with and without --low-vram?",
                "Why is running voyager-trellis in a CLI loop slow for batch 3D generation?"
            ],
            "attributes": {
                "publisher": "voyager-so",
                "peak_vram_resident_gb": 18,
                "peak_vram_low_gb": 3,
                "target_triangles": 700000,
                "low_poly_triangles": 50000,
                "cli_load_minutes_min": 1,
                "cli_load_minutes_max": 2,
                "license": "mit",
                "checked": "2026-12-27"
            }
        }
    },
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
            "level": 84,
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
                "license": "mit",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "transnormal2-adapter",
        "source_file": CDIR / "Longxiang-ai--TransNormal-2.md",
        "anchors": [
            "BF16 Safetensors and total **1.402 GB**",
            "base model is distributed separately at [black-forest-labs/FLUX.2-klein-base-9B]",
            "cc-by-nc-4.0-and-flux-non-commercial-2.1",
            "rank 256, alpha 256",
        ],
        "decision": "Budgeting storage and commercial licensing before adopting TransNormal-2 for surface normal estimation.",
        "counterexample": "Treating the 1.402 GB Hugging Face download as a standalone commercial checkpoint fails because it requires the separate non-commercial FLUX.2-klein-base-9B base model.",
        "bit": {
            "kind": "note",
            "topic": "Surface normal model dependencies",
            "title": "TransNormal-2 ships 1.402 GB of BF16 adapters without its FLUX.2 9B base model",
            "short": "The repository contains only LoRA, LCM, and GRM adapter weights under dual non-commercial terms; FLUX.2-klein-base-9B is downloaded separately.",
            "text": "TransNormal-2 distributes three BF16 Safetensors files totaling 1.402 GB: lora_core_predictor (rank 256, alpha 256), lcm_normal (Local Continuity Module), and grm (Geometric Refinement Module). The card states these files hold adapter tensors only and require obtaining black-forest-labs/FLUX.2-klein-base-9B separately under its access terms. The model card lists dual non-commercial licensing (cc-by-nc-4.0-and-flux-non-commercial-2.1).",
            "link": "https://huggingface.co/Longxiang-ai/TransNormal-2",
            "at": "2026-12-27",
            "level": 83,
            "categories": ["PBR materials", "Model licensing"],
            "labels": ["TransNormal-2", "Surface normals", "FLUX.2"],
            "asked_as": [
                "Is TransNormal-2 a standalone checkpoint or does it need a separate FLUX.2 base model?",
                "Can TransNormal-2 weights be used commercially?"
            ],
            "attributes": {
                "publisher": "Longxiang-ai",
                "weight_gb": 1.402,
                "precision": "BF16",
                "lora_rank": 256,
                "base_model": "black-forest-labs/FLUX.2-klein-base-9B",
                "license": "cc-by-nc-4.0-and-flux-non-commercial-2.1",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "stablematerials-base",
        "source_file": CDIR / "gvecchio--StableMaterials.md",
        "anchors": [
            "base model** in both the LDM and LCM",
            "refiner model, along with its pipeline and the inpainting pipeline, will be released shortly",
            "low-resolution (512x512) material maps",
            "trust_remote_code=True",
        ],
        "decision": "Planning output resolution and security settings when loading gvecchio/StableMaterials in Diffusers.",
        "counterexample": "Expecting native 2K refined PBR outputs or safe default Diffusers loading without trust_remote_code=True fails on the current Hugging Face release.",
        "bit": {
            "kind": "note",
            "topic": "Diffusion PBR texture generation",
            "title": "StableMaterials Hugging Face release includes only the 512x512 base model and needs trust_remote_code",
            "short": "The published Diffusers repo omits the refiner and inpainting pipelines and requires executing custom pipeline code.",
            "text": "The StableMaterials Hugging Face model card notes that the repository contains only the 512x512 base model in LDM and LCM versions for generating five PBR maps (basecolor, roughness, metallic, height, and normal), while the refiner and inpainting pipelines are not yet included. Loading it in Diffusers requires trust_remote_code=True, and seamless tileability is achieved by rolling feature maps across convolutional and attention layers in the U-Net.",
            "link": "https://huggingface.co/gvecchio/StableMaterials",
            "at": "2026-12-27",
            "level": 82,
            "categories": ["PBR materials", "Diffusion pipelines"],
            "labels": ["StableMaterials", "Diffusers", "Tileable PBR"],
            "asked_as": [
                "Does gvecchio/StableMaterials on Hugging Face include the high-res refiner pipeline?",
                "Why does StableMaterials require trust_remote_code=True in Diffusers?"
            ],
            "attributes": {
                "publisher": "gvecchio",
                "base_resolution": "512x512",
                "pbr_maps": 5,
                "requires_trust_remote_code": True,
                "license": "openrail",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "ultratex-2k-speedup",
        "source_file": UDIR / "yiboz2001--UltraTex.md",
        "anchors": [
            "2048×2048",
            "Background Token Dropping (BTD)",
            "20.6×–91.1×** training speedup",
            "22.3×–74.6×** end-to-end inference speedup",
        ],
        "decision": "Evaluating how UltraTex scales multi-view 3D mesh diffusion texturing to 2048x2048 without dense attention blowup.",
        "counterexample": "Dense multi-view diffusion at 2048x2048 wastes sequence compute on empty background regions, whereas UltraTex drops background tokens before the DiT while keeping original RoPE indices.",
        "bit": {
            "kind": "measurement",
            "topic": "2K multi-view 3D texturing",
            "title": "UltraTex accelerates 2048x2048 3D texturing 22.3x to 74.6x via background token dropping",
            "short": "Discarding background tokens before the DiT with preserved RoPE indices and block-sparse attention cuts dense multi-view overhead.",
            "text": "UltraTex (SIGGRAPH Asia 2026) targets 2048x2048 multi-view diffusion 3D texturing by combining Background Token Dropping before the DiT backbone (keeping original RoPE indices to preserve multi-view geometry), top-k Block-Sparse Attention over foreground tokens, and Foreground-Aware VAE Decoding. On common samples in the G-buffer TexVerse dataset, the authors report 20.6x to 91.1x training speedup and 22.3x to 74.6x end-to-end inference speedup over the dense baseline.",
            "link": f"https://github.com/yiboz2001/UltraTex/blob/{ULTRATEX_SHA}/README.md",
            "at": "2026-12-27",
            "level": 84,
            "categories": ["3D texturing", "Diffusion optimization"],
            "labels": ["UltraTex", "2K texturing", "Sparse attention"],
            "asked_as": [
                "How does UltraTex achieve 2048x2048 multi-view 3D texturing speedups?",
                "What inference speedup did UltraTex report on G-buffer TexVerse?"
            ],
            "attributes": {
                "publisher": "yiboz2001",
                "resolution": "2048x2048",
                "train_speedup_min": 20.6,
                "train_speedup_max": 91.1,
                "infer_speedup_min": 22.3,
                "infer_speedup_max": 74.6,
                "dataset": "G-buffer TexVerse",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "normalcrafter-vram",
        "source_file": UDIR / "Binyr--NormalCrafter.md",
        "anchors": [
            "requires a GPU with ~20GB memory for 1024x576 resolution",
            "Low-resolution inference requires a GPU with ~6GB memory",
            "temporally consistent normal sequences",
        ],
        "decision": "Choosing GPU hardware tiers for temporally consistent video normal-map generation with NormalCrafter.",
        "counterexample": "Running high-resolution 1024x576 inference on a 12 GB consumer GPU will exceed the ~20 GB memory requirement, whereas low-resolution mode fits inside ~6 GB.",
        "bit": {
            "kind": "note",
            "topic": "Video normal estimation hardware",
            "title": "NormalCrafter video normal inference needs about 20 GB VRAM at 1024x576 or 6 GB at low resolution",
            "short": "The official NormalCrafter repository lists two GPU memory tiers for temporally consistent video normal extraction.",
            "text": "NormalCrafter generates temporally consistent surface normal sequences from open-world videos of arbitrary length. Its official repository documents that high-resolution inference at 1024x576 requires a GPU with about 20 GB of memory, whereas low-resolution inference requires a GPU with about 6 GB of memory.",
            "link": f"https://github.com/Binyr/NormalCrafter/blob/{NORMALCRAFTER_SHA}/README.md",
            "at": "2026-12-27",
            "level": 82,
            "categories": ["Video geometry", "Surface normals"],
            "labels": ["NormalCrafter", "Video normals", "VRAM"],
            "asked_as": [
                "How much GPU memory does NormalCrafter need at 1024x576?",
                "Can NormalCrafter run on an 8 GB GPU?"
            ],
            "attributes": {
                "publisher": "Binyr",
                "high_res": "1024x576",
                "high_res_vram_gb": 20,
                "low_res_vram_gb": 6,
                "license": "apache-2.0",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "marigold-iid-appearance",
        "source_file": CDIR / "prs-eth--marigold-iid-appearance-v1-1.md",
        "anchors": [
            "Albedo**: The predicted values are between 0 and 1, sRGB space.",
            "Roughness and metallicity**: The predicted values are between 0 and 1, linear space.",
            "longer side 768 pixels",
            "ensemble size larger than 2",
        ],
        "decision": "Configuring color-space conversions and input resizing when piping Marigold IID Appearance maps into a PBR renderer.",
        "counterexample": "Treating all outputs as linear or all as sRGB introduces gamma errors because albedo is sRGB while roughness and metallicity are linear.",
        "bit": {
            "kind": "note",
            "topic": "Intrinsic image decomposition color spaces",
            "title": "Marigold IID Appearance outputs sRGB albedo but linear roughness and metallicity",
            "short": "For optimal results resize the longer input side to 768 pixels with DDIM (1 to 50 steps); uncertainty maps require ensemble size above 2.",
            "text": "The prs-eth marigold-iid-appearance-v1-1 model card specifies mixed output color spaces for its InteriorVerse PBR decomposition: both input image and predicted albedo are in sRGB (0 to 1), whereas predicted roughness and metallicity are in linear space (0 to 1). Because it inherits Stable Diffusion 2's effective resolution, the authors recommend resizing larger inputs to a 768-pixel longer side with DDIM and 1 to 50 denoising steps; per-modality uncertainty maps are produced only when ensemble size is larger than 2.",
            "link": "https://huggingface.co/prs-eth/marigold-iid-appearance-v1-1",
            "at": "2026-12-27",
            "level": 86,
            "categories": ["PBR materials", "Color management"],
            "labels": ["Marigold IID", "Albedo", "Color space"],
            "asked_as": [
                "Are Marigold IID Appearance albedo and roughness outputs in sRGB or linear space?",
                "What input resolution and ensemble size does Marigold IID Appearance expect?"
            ],
            "attributes": {
                "publisher": "ETH Zurich PRS",
                "albedo_space": "sRGB",
                "roughness_space": "linear",
                "metallicity_space": "linear",
                "optimal_long_side_px": 768,
                "ddim_steps_min": 1,
                "ddim_steps_max": 50,
                "min_uncertainty_ensemble": 3,
                "license": "openrail++",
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
        "decision": "Avoiding gamma mismatches when switching between Marigold IID Appearance and Marigold IID Lighting.",
        "counterexample": "Applying an sRGB-to-linear decode on Marigold IID Lighting's albedo double-linearizes the map because all three Lighting outputs are already linear.",
        "bit": {
            "kind": "note",
            "topic": "Intrinsic image decomposition color spaces",
            "title": "Marigold IID Lighting takes sRGB input and outputs linear albedo, shading, and residual",
            "short": "Unlike the Appearance variant's sRGB albedo, all three Lighting outputs follow I = A*S+R in linear 0 to 1 space.",
            "text": "The prs-eth marigold-iid-lighting-v1-1 model card documents HyperSim intrinsic decomposition (I = A*S+R) into albedo, diffuse shading, and non-diffuse residual. While the input image is sRGB, all three predicted outputs are in linear space between 0 and 1. Like the Appearance variant, it targets a 768-pixel longer side with the DDIM scheduler over 1 to 50 denoising steps and outputs uncertainty maps only when ensemble size is larger than 2.",
            "link": "https://huggingface.co/prs-eth/marigold-iid-lighting-v1-1",
            "at": "2026-12-27",
            "level": 85,
            "categories": ["Relighting", "Color management"],
            "labels": ["Marigold IID", "Intrinsic lighting", "Linear space"],
            "asked_as": [
                "Is Marigold IID Lighting albedo in sRGB or linear space?",
                "How does Marigold IID Lighting differ from Marigold IID Appearance?"
            ],
            "attributes": {
                "publisher": "ETH Zurich PRS",
                "input_space": "sRGB",
                "output_space": "linear",
                "optimal_long_side_px": 768,
                "ddim_steps_min": 1,
                "ddim_steps_max": 50,
                "license": "openrail++",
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
            "topic": "ComfyUI TRELLIS.2 model layout",
            "title": "Comfy-Org TRELLIS.2 splits five safetensors across clip_vision, diffusion_models, and vae",
            "short": "ComfyUI's repackaged MIT TRELLIS.2 separates DINOv3, bf16/int8 diffusion weights, and distinct shape and texture VAEs.",
            "text": "Comfy-Org's MIT-licensed ComfyUI repackaging of microsoft/TRELLIS.2-4B places five safetensors files across three ComfyUI model directories: dino_v3_vit_l.safetensors in models/clip_vision/, trellis_2_int8_convrot.safetensors and trellis_2_bf16.safetensors in models/diffusion_models/, and two separate VAEs (trellis_2_shape_vae_bf16.safetensors and trellis_2_texture_vae_bf16.safetensors) in models/vae/.",
            "link": "https://huggingface.co/Comfy-Org/TRELLIS.2",
            "at": "2026-12-27",
            "level": 83,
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
                "license": "mit",
                "checked": "2026-12-27"
            }
        }
    },
    {
        "slug": "diffusionlight-turbolora",
        "source_file": CDIR / "DiffusionLight--TurboLoRA.md",
        "anchors": [
            "DiffusionLight-Turbo",
            "30 seconds",
            "30 Minutes",
            "StableDiffusionXLControlNetInpaintPipeline",
        ],
        "decision": "Choosing between original DiffusionLight and TurboLoRA for single-image chrome-ball HDR environment estimation.",
        "counterexample": "Running the unaccelerated DiffusionLight baseline takes 30 minutes per image, whereas adding the MIT-licensed SDXL TurboLoRA drops inference to 30 seconds.",
        "bit": {
            "kind": "measurement",
            "topic": "Single-image HDR lighting estimation",
            "title": "DiffusionLight TurboLoRA cuts chrome-ball lighting estimation from 30 minutes to 30 seconds",
            "short": "The MIT-licensed SDXL ControlNet inpainting LoRA accelerates mirrored chrome-ball relighting probes 60x.",
            "text": "DiffusionLight's MIT-licensed TurboLoRA fine-tunes stabilityai/stable-diffusion-xl-base-1.0 for the StableDiffusionXLControlNetInpaintPipeline to inpaint normally exposed and underexposed mirrored chrome-ball spheres for lighting estimation. According to the model card's side-by-side comparison, DiffusionLight-Turbo finishes in 30 seconds compared to 30 minutes for original DiffusionLight.",
            "link": "https://huggingface.co/DiffusionLight/TurboLoRA",
            "at": "2026-12-27",
            "level": 82,
            "categories": ["Relighting", "Diffusion pipelines"],
            "labels": ["DiffusionLight", "TurboLoRA", "Chrome ball"],
            "asked_as": [
                "How much faster is DiffusionLight TurboLoRA than original DiffusionLight?",
                "What base pipeline and license does DiffusionLight TurboLoRA use?"
            ],
            "attributes": {
                "publisher": "DiffusionLight",
                "turbo_seconds": 30,
                "baseline_minutes": 30,
                "base_model": "stabilityai/stable-diffusion-xl-base-1.0",
                "license": "mit",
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
        "counterexample": "Whereas 4B-parameter models like TRELLIS.2 require at least 24 GB VRAM, TripoSG's 1.5B SDF rectified-flow transformer lists a >8 GB CUDA VRAM requirement.",
        "bit": {
            "kind": "note",
            "topic": "Image-to-3D model hardware sizing",
            "title": "TripoSG runs a 1.5B rectified-flow SDF transformer on 2,048 tokens with over 8 GB VRAM",
            "short": "VAST AI's MIT-licensed single-image 3D shape model targets CUDA GPUs above 8 GB VRAM.",
            "text": "VAST AI's MIT-licensed TripoSG converts a single image into a 3D mesh using a 1.5B-parameter rectified-flow transformer operating on 2,048 latent tokens paired with an SDF-based VAE and cross-attention image conditioning. The official Hugging Face model card lists a CUDA-capable GPU with more than 8 GB VRAM as its hardware requirement.",
            "link": "https://huggingface.co/VAST-AI/TripoSG",
            "at": "2026-12-27",
            "level": 81,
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
                "license": "mit",
                "checked": "2026-12-27"
            }
        }
    },
]

pkt_dir = BASE / "runs/material-net/review-packets"
pkt_dir.mkdir(parents=True, exist_ok=True)

all_clean = True
review_summary = []
for c in candidates:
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
    review_summary.append({"slug": c["slug"], "link": c["bit"]["link"], **out})
    status = "PASS" if not out["review"] else f"FLAGS: {out['review']}"
    print(f"  [{status:24s}] {c['slug']:28s} | {c['bit']['title']}")
    if out["review"]:
        all_clean = False

(pkt_dir / "review_summary.json").write_text(json.dumps(review_summary, indent=2) + "\n")
print(f"\nreview_draft.py total: {len(candidates)} checked, all_clean={all_clean}")

# Stage Batch 1 (8 bits) and Batch 2 (6 bits) for research.py check
b1 = {"bits": [c["bit"] for c in candidates[:8]]}
b2 = {"bits": [c["bit"] for c in candidates[8:]]}
(BASE / "runs/material-net-bits-batch1.json").write_text(json.dumps(b1, indent=2, ensure_ascii=False) + "\n")
(BASE / "runs/material-net-bits-batch2.json").write_text(json.dumps(b2, indent=2, ensure_ascii=False) + "\n")
print("Staged runs/material-net-bits-batch1.json (8) and runs/material-net-bits-batch2.json (6)")
