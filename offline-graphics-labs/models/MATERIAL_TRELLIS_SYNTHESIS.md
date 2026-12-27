# Material-Net, TRELLIS & 3D/PBR Runtime Audit Synthesis

- **Audit Completed**: 2026-12-27 UTC (resuming and completing the `2026-12-27 11:35:46 EST` crash-interrupted pass)
- **Scope**: 37 Hugging Face model listings (`559` files, `215` weight files, `431.590 GB` listed metadata total; `34` downloaded model cards + `3` gated HTTP 401), `48` GitHub release targets (`28` with GitHub latest release, `19` carrying binary release assets, `20` source-only / no latest release), `21` mesh runtime upstreams, `9` additional model runtime upstreams, `9` workflow-registry upstreams, `4` crash-cutoff GitHub repositories (+ UltraTex name-collision resolution), and ComfyUI / AUTOMATIC1111 marketplace registries.
- **Method**: Strictly metadata-only. Zero model weights downloaded, zero third-party installers or notebooks executed, zero gated forms accepted. Every commit SHA, Hugging Face revision, file count, byte count, license label, and runtime caveat below comes directly from pinned JSON/Markdown evidence saved in `runs/material-net/` and `portfolio/private/data/`.

---

## 1. Resolution of the 4 GitHub Repositories Cut Off at 11:35:46 EST

| Target Repo | HTTP / Branch | License | Key Verified Findings |
|---|---|---|---|
| `voyager-so/voyager-trellis` | **200 OK** (`main`, pushed `2026-12-24`) | MIT (code); weights MIT; **DINOv3 gated** | CLI and Python wrapper (`TrellisTurbo`) for `voyager-so/TRELLIS.2-Turbo`. Generates **10 image-to-3D variations in one batch** (512 shape flow) then refines a picked index through the 1024 cascade and exports GLB targeting **700,000 triangles** with **2048² textures** (`--target-tris 50000` preview option). Automatically falls back to `microsoft/TRELLIS.2-4B` (4 steps, guidance 1) if the Turbo repo is unreachable. Peak VRAM: **~18 GB** resident (24 GB GPU) or **~3 GB** with `--low-vram`; CLI cold-loads weights (~1–2 min/call). Requires NVIDIA CUDA + manual build of TRELLIS.2 extensions (`o-voxel`, `CuMesh`, `FlexGEMM`, `nvdiffrast`, `flash-attn`) + gated `facebook/dinov3-vitl16-pretrain-lvd1689m` + pinned MIT `ZhengPeng7/BiRefNet` (`ee8863f3`). |
| `TencentARC/Pixal3D` (`master` & `paper`) | **200 OK** (`master` @ `f7cf38429b`, `paper` @ `ecca45f82e`, plus `pr-12`) | MIT (`NOTICE` third-party terms apply) | **Two materially different architectures live on separate branches**: **`master`** (May–Sep 2026, default) is rebuilt on the **TRELLIS.2 O-Voxel backbone** (3-stage cascade: Sparse Structure 32→64, Shape 256→512→1024, Texture 256→512→1024; default inference resolution **1536**, `--low_vram` drops default to **1024**; supports `ATTN_BACKEND=sdpa` without `flash_attn`; requires `natten==0.21.0` + custom `utils3d-0.0.2` wheel; HF model `TencentARC/Pixal3D`, 46.045 GB). **`paper`** branch reproduces the SIGGRAPH 2026 paper on the **Direct3D-S2 backbone** (requires `torchsparse` + `google-sparsehash`, loads `TencentARC/Pixal3D-D`, 9.328 GB, with optional 2-stage MoGe FOV estimation). Note: `main` branch does not exist (404) despite the README branch table naming `main` instead of `master`. |
| `DiffusionLight/DiffusionLight-Turbo-diffusers` | **200 OK** (`main`, pushed `2025-07-02`) | MIT | Minimal 127-line Diffusers `0.33.0` implementation (`inpaint.py`) for single-pass HDR chrome-ball light-probe estimation (**~30 s vs ~30 min** original DiffusionLight, ~60× speedup). Loads SDXL + `diffusers/controlnet-depth-sdxl-1.0` + `Intel/dpt-large`, inserts a 256 px chrome ball into a 1024×1024 depth map (20 px dilated mask), monkey-patches `pipe.prepare_mask_latents` from `"nearest"` to `"bilinear"`, and swaps `turbo` LoRA (scale `1.0`) → `exposure` LoRA (scale `0.75`) at timestep `t <= 800` across EVs `[0, -2.5, -5]`. **Two code-verified bugs/caveats**: (1) `inpaint.py` lines 26–27 still reference `"DiffusionLight/Flickr2K"` and `"DiffusionLight/DiffusionLight"` even though `DiffusionLight/TurboLoRA` warns Diffusers `0.33.0` broke compatibility with `Flickr2K` and moved the weights to `TurboLoRA`; (2) lines 87–89 mutate `prompt_embeds` / `pooled_prompt_embeds` in-place inside `for ev in ALL_EVS`, compounding interpolation across subsequent EV passes. |
| `ZqlwMatt/UltraTex` vs `yiboz2001/UltraTex` | **404 Not Found** (`ZqlwMatt/UltraTex`) / **200 OK** (`yiboz2001/UltraTex` @ `a726678f3f`) | Code MIT / Weights `flux-non-commercial-license` | **Critical SIGGRAPH Asia 2026 Name Collision**: Two distinct papers share the exact name **UltraTex**: **(A)** `Jingzhi03/UltraTex` (*"UltraTex: Aligning Physical Knowledge for High-Fidelity PBR Texture Generation"*, Bao et al., SIGGRAPH Asia TOG 2026) has **0 weight files** on Hugging Face (only 5 metadata/teaser files, 4 MB) and its GitHub code badge (`https://github.com/ZqlwMatt/UltraTex`) returns **HTTP 404**. **(B)** `yiboz2001/UltraTex` (*"UltraTex: Unleashing 2K Multi-View Diffusion for 3D Texturing"*, Zhang et al., SIGGRAPH Asia 2026, arXiv:2609.23169) is live on GitHub with ModelScope weights `Yibo-Zhang/UltraTex` and ComfyUI single-file repackage `Comfy-Org/UltraTex` (31.206 GB, 8 safetensors). Uses Background Token Dropping (BTD) + Block-Sparse Attention (BSA, Triton `3.1.0`) + Foreground-Aware VAE Decoding on FLUX.1-dev and FLUX.2-Klein (4B/9B), reporting **20.6×–91.1×** training and **22.3×–74.6×** inference speedup at 2048×2048. `Comfy-Org/UltraTex` inherits `black-forest-labs/FLUX.2-klein-9B`'s `flux-non-commercial-license`. |

---

## 2. Deep-Dive Synthesis of Key Audited Model Families

### 2.1 TRELLIS & TRELLIS.2 Ecosystem
- **`microsoft/TRELLIS-image-large`** (`25e0d31ffb`, MIT, 19 files / 8 weights / `3.299 GB`, mod `2024-12-06`): Original SLAT image-to-3D model (arXiv:2412.01506).
- **`microsoft/TRELLIS.2-4B`** (`af44b45f2e`, MIT, 22 files / 9 weights / `16.237 GB`, mod `2025-12-27`): 4B-parameter flow-matching transformer built on the field-free **O-Voxel** sparse voxel structure (arXiv:2512.14692). Handles open surfaces, non-manifold topology, and full PBR (basecolor, roughness, metallic, opacity/translucency) at **512³–1536³** resolution via a 16× spatially downsampled sparse 3D VAE (~9.6K tokens for 1024³). Published H100 times: ~3 s (`512³`), ~17 s (`1024³`), ~60 s (`1536³`). Official requirements: **Linux only**, NVIDIA GPU with **≥24 GB VRAM** (verified on A100/H100), CUDA Toolkit 12.4, plus `mesh.simplify(16777216)` for nvdiffrast limit. Raw meshes may have small holes (non-watertight without post-processing).
- **`Comfy-Org/TRELLIS.2`** (`7` files / `5` weights / `18.848 GB`, MIT, mod `2026-09-23`): ComfyUI single-file repackage (`trellis_2_bf16.safetensors`, `trellis_2_int8_convrot.safetensors`, shape & texture VAEs, plus `dino_v3_vit_l.safetensors` clip_vision). Used natively by `Comfy-Org/ComfyUI` (`comfy_extras/nodes_trellis2.py`) and official template `3d_pixal3d_trellis2_image_to_model.json`.
- **`voyager-so/TRELLIS.2-Turbo`** (`32` files / `11` weights / `31.831 GB`, MIT, mod `2026-12-24`): Distilled few-step finetune of `microsoft/TRELLIS.2-4B`. Median warm ComfyUI GLB export (700k tris, 2048² textures, 9 runs): **7.95 s vs 34.09 s** (4.29×) on H100 @ 512, **10.37 s vs 47.20 s** (4.55×) on H100 @ 1024, **8.93 s vs 33.03 s** (3.70×) on L40S @ 512, **15.46 s vs 48.02 s** (3.10×) on L40S @ 1024. Watch out: total HF listing (`31.831 GB`) contains multiple packaging variants (original `pipeline.json` layout + ComfyUI single files); it is NOT a single-run download requirement.

### 2.2 Pixal3D & ComfyUI Component Packaging
- **`TencentARC/Pixal3D`** (`28` files / `11` weights / `46.045 GB`, MIT, `extra_gated_eu_disallowed: true` in frontmatter, mod `2026-08-31`) & **`TencentARC/Pixal3D-D`** (`22` files / `7` weights / `9.328 GB`, MIT, 24-byte stub card, mod `2026-05-01`).
- **`Comfy-Org/Pixal3D`** (`10` files / `7` weights / `36.427 GB`, MIT, mod `2026-11-29`): Repackages single-view & multiview BF16 + `int8_convrot` weights alongside TRELLIS.2 shape/texture VAEs. **Important licensing/provenance note**: `clip_vision/dino_v3_L_naf_fp32.safetensors` merges Meta's gated `facebook/dinov3-vitl16-pretrain-lvd1689m` (DINOv3 License) with Valeo's `valeoai/NAF` (`naf_release.pth`, Apache-2.0) into one safetensors file — inheriting DINOv3's license even though the top-level repo tag says `mit`.

### 2.3 PBR Material Generation & Intrinsic Decomposition
- **`Comfy-Org/Comfy-Tatami`** (`52` files / `12` weights / `29.874 GB`, Apache-2.0, mod `2026-12-22`): Five rank-128 PBR LoRAs (`basecolor`, `normal`, `height`, `roughness`, `ao`) fine-tuned on a 4-bit `Qwen/Qwen-Image-Edit-2509` base starting from `huawei-bayerlab/marigold-v2-0` LoRAs. Trained on 3,543 free Quixel Megascans materials (Fab) + 2,869 `gvecchio/MatSynth` materials (basecolor & AO use Megascans only; normal/height/roughness use both), 1024 px random crops from 2048 px top-down Blender renders. Each LoRA pairs with its corresponding Marigold v2 VAE & precomputed conditioning (`albedo` for basecolor/roughness, `depth_log_stage2` for height/AO, `normals` for normal). Supported by official templates `image_tatami_i2mat.json` and `image_tatami_t2mat.json`.
- **`huawei-bayerlab/marigold-v2-0`** (`33` files / `19` weights / `17.254 GB`, Apache-2.0, mod `2026-09-13`) & **`Comfy-Org/marigold-v2-0`** (`12` files / `10` weights / `26.379 GB`, Apache-2.0, mod `2026-11-22`): SIGGRAPH Asia 2026 / ACM TOG 45(6) DiT dense-prediction LoRAs on `Qwen/Qwen-Image-Edit-2509` (depth, layered see-through depth behind glass, camera-space unit normals, linear RGB albedo). Uses precomputed `qwen_text_embeddings/`, eliminating the Qwen text encoder at inference. GPU memory: **~17 GB at 1024²** (fits 24 GB card) and **~29 GB at 2048²** (requires 32 GB card). Native ComfyUI support via `comfy_extras/nodes_marigold.py`.
- **`prs-eth/marigold-{iid-appearance,iid-lighting,normals}-v1-1`** (`23–24` files / `12` weights / `15.48 GB` each, OpenRAIL++, Diffusers-native): Earlier SD-based intrinsic decomposition & normals family (arXiv:2505.09358).
- **`gvecchio/StableMaterials`** (`26` files / `5` weights / `8.931 GB`, OpenRAIL, mod `2025-04-05`): Semi-supervised 512×512 tileable PBR generator (Basecolor, Normal, Height, Roughness, Metallic) trained on 6,198 MatSynth + Deschaintre PBR materials + 4,000 SDXL pairs, using Feature Rolling for seamless tiling. Ships both 50-step LDM and 4-step `unet_lcm` consistency model. **Caveats**: Requires `trust_remote_code=True` in Diffusers; the card explicitly notes the refiner model and inpainting pipeline remain unreleased.
- **`InvokeAI/pbr-material-maps`** (`4` files / `2` weights / `0.040 GB`, Apache-2.0, mod `2025-12-29`): Lightweight 40 MB safetensors conversion of Joey Ballentine's Material-Map-Generator for InvokeAI's PBR filter.
- **`supra3d/supra-tex`** (`14` files / `4` weights / `16.894 GB`, mod `2026-12-26`): Mesh texture completion (`8.380 GB` default completion + `134 MB` Qwen-licensed material adapter = `8.514 GB` active subtotal; two legacy fallback shards double listed size) referencing 6 external HF repos (`57.417 GB` total matched paths).

### 2.4 Metric Depth, Surface Normals & Video Matting
- **`apple/DepthPro2` family** (`apple/DepthPro2` `0.025 GB` meta/hub repo with 0 weights; `DepthPro2-S` `0.097 GB`; `DepthPro2-focal` `0.094 GB`; **`DepthPro2-coreml`** `19` files / `10` weights / `3.029 GB`, all `apple-amlr` non-commercial research license, mod `2026-11-20`): Temporally consistent metric monocular depth (arXiv:2611.26603). `DepthPro2-coreml` ships ready-to-run macOS 15+ Apple Silicon `.mlpackage` bundles (`S` 51 MB, `B` 188 MB, `L` 891 MB, `H+` 1.6 GB, `fov_512x896` 91 MB) using a stateful 4-frame temporal window (`w4` — call `model.makeState()` per new video) and 5 resolution functions (`res_640x360` to `res_1280x720`). Peak RAM scales steeply with resolution: **S uses ~1.5 GB at 854×480 vs ~5 GB at 1280×720**; **L uses ~4 GB at 480p vs ~18 GB at 720p** (exceeding 16 GB Macs). Metric depth formula: `f_px / (W * inverse_depth)`.
- **`Yanrui95/NormalCrafter`** (`11` files / `3` weights / `4.509 GB`, Apache-2.0, mod `2025-04-06`, upstream `Binyr/NormalCrafter`): Temporally consistent video normal estimation; HF card is a 31-byte stub (`license: apache-2.0` only), so setup details must be read from GitHub `Binyr/NormalCrafter`.
- **`Longxiang-ai/TransNormal-2`** (`10` files / `3` weights / `1.402 GB`, `cc-by-nc-4.0-and-flux-non-commercial-2.1`, mod `2026-09-09`): Single-step rectified-flow normal predictor (rank-256 LoRA + LCM + GRM, BF16 safetensors) targeting transparent/general objects; requires separate `black-forest-labs/FLUX.2-klein-base-9B` base model.
- **`depth-anything/Video-Depth-Anything-Small`** (`3` files / `1` weight / `0.116 GB`, Apache-2.0) & **`PeiqingYang/MatAnyone2`** (`5` files / `1` weight / `0.141 GB`, license unspecified on HF; upstream `pq-yang/MatAnyone2` carries `v1.0.0` binary release asset `141.4 MB`).

### 2.5 Other 3D Baselines & 3 Gated Repos (HTTP 401)
- **Open baselines**: `tencent/Hunyuan3D-2.1` (`14.910 GB`), `tencent/Hunyuan3D-2mini` (`25.259 GB`, 0.6B shape generator; `extra_gated_eu_disallowed: true`), `Comfy-Org/Hunyuan-3D-2.1` (`7.366 GB` ComfyUI repackage, all `tencent-hunyuan-community`); `VAST-AI/TripoSG` (`7.946 GB`, MIT); `TencentARC/InstantMesh` (`7.268 GB`, Apache-2.0); `stabilityai/TripoSR` (`1.680 GB`, MIT).
- **3 Gated Repos (HTTP 401 on card fetch — zero forms accepted)**:
  1. `facebook/hyden-mogev2-surface-normal` (`manual` gate, `fair-noncommercial-research-license`, 3 files / 1 weight / `1.459 GB`, upstream `facebookresearch/metadepth`).
  2. `facebook/sam-3d-objects` (`manual` gate, `other` license, 31 files / 10 weights / `13.167 GB`, upstream `facebookresearch/sam-3d-objects`).
  3. `stabilityai/stable-fast-3d` (`auto` gate, `stabilityai-ai-community`, 6 files / 1 weight / `4.027 GB`, upstream `Stability-AI/stable-fast-3d`).

---

## 3. Complete 37-Model Hugging Face Inventory (`runs/material-net/evidence/rechecked.json`)

All 37 listings passed exact file-tree metadata recheck (`559` files total, `215` weight files, `431.590 GB` total listed bytes):

| Model ID | Category | Files (Weights) | Listed GB | Gate | License | Modified | Card |
|---|---|---:|---:|---|---|---|---:|
| `Comfy-Org/Comfy-Tatami` | PBR / 3D Texturing | 52 (12) | 29.874 | No | `apache-2.0` | 2026-12-22 | 8,957 B |
| `Comfy-Org/Hunyuan-3D-2.1` | Image-to-3D / Mesh | 3 (1) | 7.366 | No | `tencent-hunyuan-community` | 2026-10-28 | 1,399 B |
| `Comfy-Org/Pixal3D` | Image-to-3D / Mesh | 10 (7) | 36.427 | No | `mit` (+DINOv3/NAF) | 2026-11-29 | 2,902 B |
| `Comfy-Org/TRELLIS.2` | Image-to-3D / Mesh | 7 (5) | 18.848 | No | `mit` | 2026-09-23 | 1,636 B |
| `Comfy-Org/UltraTex` | PBR / 3D Texturing | 10 (8) | 31.206 | No | `flux-non-commercial-license` | 2026-11-23 | 2,575 B |
| `Comfy-Org/marigold-v2-0` | Depth / Normals / Intrinsic | 12 (10) | 26.379 | No | `apache-2.0` | 2026-11-22 | 4,753 B |
| `DiffusionLight/ExposureLoRA` | Lighting / HDR Probes | 3 (1) | 0.023 | No | `mit` | 2025-06-07 | 378 B |
| `DiffusionLight/TurboLoRA` | Lighting / HDR Probes | 3 (1) | 0.023 | No | `mit` | 2025-07-03 | 6,495 B |
| `InvokeAI/pbr-material-maps` | PBR / 3D Texturing | 4 (2) | 0.040 | No | `apache-2.0` | 2025-12-29 | 258 B |
| `Jingzhi03/UltraTex` | PBR / 3D Texturing | 5 (0) | 0.004 | No | `unspecified` (code 404) | 2026-09-21 | 2,877 B |
| `Longxiang-ai/TransNormal-2` | Depth / Normals / Intrinsic | 10 (3) | 1.402 | No | `cc-by-nc-4.0 + flux-nc-2.1` | 2026-09-09 | 4,218 B |
| `PeiqingYang/MatAnyone2` | Video Matting / Utility | 5 (1) | 0.141 | No | `unspecified` | 2026-03-17 | 3,048 B |
| `TencentARC/InstantMesh` | Image-to-3D / Mesh | 7 (5) | 7.268 | No | `apache-2.0` | 2024-04-11 | 1,288 B |
| `TencentARC/Pixal3D` | Image-to-3D / Mesh | 28 (11) | 46.045 | No | `mit` (`eu_disallowed` tag) | 2026-08-31 | 13,251 B |
| `TencentARC/Pixal3D-D` | Image-to-3D / Mesh | 22 (7) | 9.328 | No | `mit` | 2026-05-01 | 24 B |
| `VAST-AI/TripoSG` | Image-to-3D / Mesh | 11 (3) | 7.946 | No | `mit` | 2025-03-28 | 1,465 B |
| `Yanrui95/NormalCrafter` | Depth / Normals / Intrinsic | 11 (3) | 4.509 | No | `apache-2.0` | 2025-04-06 | 31 B |
| `apple/DepthPro2` | Depth / Normals / Intrinsic | 10 (0) | 0.025 | No | `apple-amlr` | 2026-11-20 | 6,877 B |
| `apple/DepthPro2-S` | Depth / Normals / Intrinsic | 5 (1) | 0.097 | No | `apple-amlr` | 2026-11-20 | 4,171 B |
| `apple/DepthPro2-coreml` | Depth / Normals / Intrinsic | 19 (10) | 3.029 | No | `apple-amlr` | 2026-11-20 | 5,597 B |
| `apple/DepthPro2-focal` | Depth / Normals / Intrinsic | 5 (1) | 0.094 | No | `apple-amlr` | 2026-11-20 | 3,586 B |
| `depth-anything/Video-Depth-Anything-Small` | Depth / Normals / Intrinsic | 3 (1) | 0.116 | No | `apache-2.0` | 2025-01-23 | 1,111 B |
| `facebook/hyden-mogev2-surface-normal` | Depth / Normals / Intrinsic | 3 (1) | 1.459 | **manual** | `fair-noncommercial-research` | 2026-05-20 | 401 gated |
| `facebook/sam-3d-objects` | Image-to-3D / Mesh | 31 (10) | 13.167 | **manual** | `other` | 2026-06-12 | 401 gated |
| `gvecchio/StableMaterials` | PBR / 3D Texturing | 26 (5) | 8.931 | No | `openrail` | 2025-04-05 | 6,360 B |
| `huawei-bayerlab/marigold-v2-0` | Depth / Normals / Intrinsic | 33 (19) | 17.254 | No | `apache-2.0` | 2026-09-13 | 7,753 B |
| `microsoft/TRELLIS-image-large` | Image-to-3D / Mesh | 19 (8) | 3.299 | No | `mit` | 2024-12-06 | 464 B |
| `microsoft/TRELLIS.2-4B` | Image-to-3D / Mesh | 22 (9) | 16.237 | No | `mit` | 2025-12-27 | 6,417 B |
| `prs-eth/marigold-iid-appearance-v1-1` | Depth / Normals / Intrinsic | 23 (12) | 15.483 | No | `openrail++` | 2025-05-20 | 6,128 B |
| `prs-eth/marigold-iid-lighting-v1-1` | Depth / Normals / Intrinsic | 24 (12) | 15.483 | No | `openrail++` | 2025-05-20 | 6,501 B |
| `prs-eth/marigold-normals-v1-1` | Depth / Normals / Intrinsic | 23 (12) | 15.482 | No | `openrail++` | 2025-05-20 | 5,510 B |
| `stabilityai/TripoSR` | Image-to-3D / Mesh | 6 (1) | 1.680 | No | `mit` | 2024-08-09 | 2,488 B |
| `stabilityai/stable-fast-3d` | Image-to-3D / Mesh | 6 (1) | 4.027 | **auto** | `stabilityai-ai-community` | 2025-04-08 | 401 gated |
| `supra3d/supra-tex` | PBR / 3D Texturing | 14 (4) | 16.894 | No | `unspecified` (MIT + Qwen) | 2026-12-26 | 2,817 B |
| `tencent/Hunyuan3D-2.1` | Image-to-3D / Mesh | 30 (6) | 14.910 | No | `tencent-hunyuan-community` | 2025-10-17 | 3,998 B |
| `tencent/Hunyuan3D-2mini` | Image-to-3D / Mesh | 22 (11) | 25.259 | No | `tencent-hunyuan-community` | 2025-10-17 | 4,319 B |
| `voyager-so/TRELLIS.2-Turbo` | Image-to-3D / Mesh | 32 (11) | 31.831 | No | `mit` | 2026-12-24 | 16,851 B |

---

## 4. Binary Release Audit (`portfolio/private/data/releases.json`: 28 Released vs 20 Source-Only)

Checking `/releases/latest` across 48 graphics, 3D, mesh, texture, and runtime repositories separates **installable binary releases** from **source-only or GitHub-release-less distributions**:

### 4.1 28 Repositories With a GitHub Latest Release (19 Carry Binary Assets; 9 Tag-Only / 0 Assets)
- **With binary assets (19)**: `Comfy-Org/ComfyUI` (`v0.50.0`, 5 Windows portable `.7z` archives, 8.63 GB total — no macOS/Linux binaries on this release), `Comfy-Org/wheels` (`torch_generic_nms` CUDA wheels), `alicevision/Meshroom` (`v2026.1.0`, 4 assets / 1.86 GB), `isl-org/Open3D` (`v0.20.0`, 50 wheels/packages / 6.29 GB), `cnr-isti-vclab/meshlab` (`MeshLab-2025.07`, 16 assets / 1.03 GB), `zeux/meshoptimizer` (`v1.3`, 4 assets / 5.6 MB), `KhronosGroup/KTX-Software` (`v4.4.2`, 32 assets / 82.8 MB), `NVIDIA-RTX/RTXNTC` (`v0.10.1-beta`, 1 asset / 183.6 MB), `upscayl/upscayl` (`v2.15.0`, 14 assets / 2.44 GB), `nihui/waifu2x-ncnn-vulkan` (`20250915`, 3 assets / 113.9 MB), `nihui/rife-ncnn-vulkan` (`20221029`, 3 assets / 1.30 GB), `RodZill4/material-maker` (`1.8`, 3 assets / 346.3 MB), `godotengine/godot` (`4.8-stable`, 34 assets / 6.08 GB), `assimp/assimp` (`v6.0.6`, 5 assets / 79.7 MB), `AcademySoftwareFoundation/OpenImageIO` (`v3.2.3.0`, 2 assets / 58.6 MB), `AcademySoftwareFoundation/openexr` (`v3.5.5`, 2 assets / 26.5 MB), `microsoft/DirectXTex` (`dec2026`, 7 assets / 3.1 MB), `GPUOpen-Tools/compressonator` (`V4.6.0`, 8 assets / 255.7 MB), `pq-yang/MatAnyone2` (`v1.0.0`, 1 asset / 141.4 MB).
- **Latest release tag present, 0 uploaded binary assets (9)** — source tarballs or external npm/crates/PyPI installs only: `KhronosGroup/glTF-Sample-Viewer` (`v1.0.10`), `google/draco` (`1.5.9`), `playcanvas/supersplat` (`v3.10.2`), `playcanvas/supersplat-viewer` (`v1.44.0`), `playcanvas/splat-transform` (`v3.13.1`), `xinntao/Real-ESRGAN` (`v0.3.0`), `bevyengine/bevy` (`v0.20.1`), `PixarAnimationStudios/OpenSubdiv` (`v3_8_0`), plus 1 additional tag-only entry in `releases.json`.

### 4.2 20 Repositories With No GitHub Latest Release (Source-Only / External Distribution)
Every major neural 3D research repository in the shortlist — `microsoft/TRELLIS`, `microsoft/TRELLIS.2`, `TencentARC/Pixal3D`, `Tencent-Hunyuan/Hunyuan3D-2.1`, `stability-ai/stable-fast-3d`, `VAST-AI-Research/TripoSR`, `VAST-AI-Research/TripoSG`, `facebookresearch/sam-3d-objects` — publishes **no GitHub Releases binary**, requiring source checkout + CUDA extension compilation + separate Hugging Face weight downloads. Likewise `KhronosGroup/glTF-Validator`, `jpcy/xatlas`, `wjakob/instant-meshes`, `blender/blender` (binaries hosted on blender.org), `meshy-dev/meshy-blender-plugin`, `InteractiveComputerGraphics/Fast-Quadric-Mesh-Simplification`, `OpenImageDenoise/oidn` / `oidn-denoiser`, `open-source-labs/meshroom`, `pbrtoolbox/Material-Maker`, `meshula/OpenSubdiv`, and `tavianator/inspector` return no GitHub latest release.

---

## 5. ComfyUI & AUTOMATIC1111 Marketplace / Registry Audit

From pinned upstream snapshots (`portfolio/private/data/workflowReg-upstreams.json`, `comfy-manager.json`, `comfy-node-map.json`, `comfy-templates.json`, `a1111-index.json`, `interfaces-source.json`):

- **ComfyUI-Manager (`Comfy-Org/ComfyUI-Manager` @ `c82f2d2a20`, 2026-12-27)**:
  - **6,187 custom node packs** (`6,147` `git-clone`, `37` `copy`, `3` `unzip`).
  - **5,777 mapped extension repositories** exposing **46,660 distinct node classes** in `extension-node-map.json`.
  - Domain keyword footprint in custom nodes: `3d` (160), `depth` (60), `normal` (55), `mesh` (37), `trellis` (15), `material` (13), `pbr` (12), `splat` (12), `hunyuan3d` (9), `pixal` (2), `diffusionlight` (2), `ebsynth` (2), `marigold` (1), `ultratex` (0 — served natively via official workflow templates & core nodes), `tatami` (0 — served via Marigold v2 / Qwen LoRA core nodes).
- **ComfyUI Official Workflow Templates (`Comfy-Org/workflow_templates` @ `0b7d926a3e`, 2026-12-24)**:
  - **903 templates across 13 categories**, including **78 templates in `Foundation / 3D & Textures`** and **63 in `Foundation / Image Tools`**.
  - Verified native local-model templates include `image_tatami_i2mat`, `image_tatami_t2mat`, `3d_pixal3d_trellis2_image_to_model`, `3d_pixal3d_multi_views`, `3d_ultratex_texture_3d_model`, `3d_hunyuan3d-v2.1`, `image_marigold_v2_depth_estimation`, `image_marigold_v2_surface_normal_estimation`, `image_marigold_v2_albedo_estimation`, plus API partner templates (`api_meshy7_*` and `api_meshy7_1_*` — note `meshy-7` sunset on Dec 31, 2026!).
  - Core `Comfy-Org/ComfyUI` (`3640a9fa3d`, 2026-12-27) already ships first-party `comfy_extras/nodes_trellis2.py` and `comfy_extras/nodes_marigold.py`.
- **AUTOMATIC1111 WebUI Extension Index (`AUTOMATIC1111/stable-diffusion-webui-extensions` @ `91f89b3778`, 2026-12-27)**:
  - **353 indexed extensions across 17 tags** (`tab`: 120, `script`: 98, `UI related`: 71, `manipulations`: 64, `prompting`: 53, `editing`: 45, `online`: 40, `animation`: 22, `extras`: 22, `models`: 17, `localization`: 17, `dropdown`: 16, `training`: 11, `query`: 9, `science`: 6, `ads`: 2).
  - Key continuity/video/upscaling plugins audited in `workflowReg-upstreams.json`: `s9roll7/ebsynth_utility` (last pushed 2023-10-23), `CiaraStrawberry/TemporalKit` (2023-10-03), `Scholar01/sd-webui-mov2mov`, `Coyote-A/ultimate-upscale-for-automatic1111` (active, 2026-12-01), plus ComfyUI counterpart `ssitu/ComfyUI_UltimateSDUpscale` (2026-06-22).

---

## 6. Cross-Cutting Engineering & Licensing Takeaways

1. **Packaging ≠ Single-Run Footprint**: Multi-variant HF repositories (`voyager-so/TRELLIS.2-Turbo` 31.8 GB, `TencentARC/Pixal3D` 46.0 GB, `Comfy-Org/Comfy-Tatami` 29.9 GB, `supra3d/supra-tex` 16.9 GB) bundle alternative precisions (BF16 vs `int8_convrot`), multiple formats, or legacy shards. Always compute exact per-workflow file subtotals instead of using repo byte totals.
2. **Transitive License & Gate Traps**: Several MIT or Apache-2.0 labeled repos depend on gated or non-commercial external components — e.g., `voyager-trellis` & `Comfy-Org/Pixal3D` depend on Meta's gated `facebook/dinov3-vitl16-pretrain-lvd1689m`, `Comfy-Org/UltraTex` & `Longxiang-ai/TransNormal-2` inherit FLUX.2-Klein non-commercial licenses, `apple/DepthPro2*` is non-commercial (`apple-amlr`), and `TencentARC/Pixal3D` & `tencent/Hunyuan3D-2mini` carry `extra_gated_eu_disallowed: true` in their HF frontmatter.
3. **Branch & Repo Identity Verification Is Mandatory**: Checking `TencentARC/Pixal3D` (`master` vs `paper` vs non-existent `main`) and the two SIGGRAPH Asia 2026 **UltraTex** papers (`Jingzhi03/UltraTex` → 404 `ZqlwMatt/UltraTex` vs `yiboz2001/UltraTex` → ModelScope `Yibo-Zhang/UltraTex` / `Comfy-Org/UltraTex`) prevents wasted setup hours and misattributed benchmarks.
