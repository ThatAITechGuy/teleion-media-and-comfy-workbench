---
license: mit
base_model: microsoft/TRELLIS.2-4B
base_model_relation: finetune
pipeline_tag: image-to-3d
library_name: trellis2
language:
  - en
tags:
  - trellis2
  - trellis
  - image-to-3d
  - 3d
  - mesh
  - glb
  - distillation
  - few-step
  - comfyui
  - diffusion-single-file
  - voyager
---

# TRELLIS.2 Turbo by Voyager

**[Try it free on Voyager →](https://voyager.so)** Upload a picture, get a textured 3D model in seconds. No install.

![One image to a textured 3D model with TRELLIS.2 Turbo](assets/gallery_4x4.jpg)

*Sixteen input pictures (inset), each with the textured GLB that the hosted Voyager TRELLIS Turbo route made from it.
The times are for that **hosted route**: 512 cascade, a ~10k-triangle GLB with 2048² textures, plus Voyager's
post-fixes. Each is server time on one warm H100: 4.3–16.8 s, median 7.2 s. The ComfyUI benchmark below uses a different workflow. Renders: Blender Cycles.*

**Up to 4.5× faster than stock TRELLIS.2 in ComfyUI** for a textured GLB using Turbo weights and the Voyager node pack with `VoyagerFastExport`.

We compared stock nodes and native export with the full Turbo package. Both workflows targeted 700,000 triangles and 2048² textures. Times are medians of nine warm runs per workflow.

| GPU | Resolution | Stock (s) | Turbo (s) | Speedup | Stock triangles | Turbo triangles |
|---|---:|---:|---:|---:|---:|---:|
| H100 | 512 | 34.09 | 7.95 | 4.29× | 699,476 | 700,000 |
| H100 | 1024 | 47.20 | 10.37 | 4.55× | 699,418 | 699,998 |
| L40S | 512 | 33.03 | 8.93 | 3.70× | 699,286 | 700,000 |
| L40S | 1024 | 48.02 | 15.46 | 3.10× | 699,172 | 699,998 |

- **10 variations of one image** in one batch with our Variations node (untextured 512 previews).
- **No measurable quality loss:** all five GSO metrics and our 60-item shape harness are within the 95% CI of the
  original. Seed variety is within 1%. 0 of 1,244 samples came out empty.
- **A drop-in weight swap.** Same architecture, VAEs and image encoder as the original. The single file loads in
  **stock ComfyUI** (native TRELLIS.2 nodes, no custom nodes needed), and the original layout loads with
  `from_pretrained`.

Built on [Microsoft TRELLIS.2](https://huggingface.co/microsoft/TRELLIS.2-4B) (MIT). Not affiliated with or endorsed
by Microsoft. The 1024 shape stage is the [SMD-TRELLIS.2](https://huggingface.co/zjwfufu/SMD-TRELLIS.2) 4-step LoRA by
Zhang et al., merged in ([credits](#credits)).

## Hosted generation with Voyager

Don't want to install CUDA extensions? **Voyager TRELLIS Turbo** runs these weights on our warm GPUs and returns a
textured GLB of about 10,000 triangles. It costs 1 credit per draft.

- **[voyager.so](https://voyager.so):** upload an image and get a GLB in the browser or the desktop app.
- **Voyager MCP:** connect it to Claude, Cursor or any MCP client and ask for a 3D model. The catalog id is
  `trellis-turbo`.
- **Voyager API:** the same model over HTTP, as `model: "trellis-turbo"`.

The first request after a quiet spell can take a few minutes while a GPU starts. After that, results take seconds.

## Files

| file | size | what | use with |
|---|---|---|---|
| `comfyui/trellis_2_turbo_bf16.safetensors` | 10.3 GB | all four flows in ComfyUI's single-file layout (bf16), the same keys, shapes and dtypes as Comfy-Org's `trellis_2_bf16` | ComfyUI `models/diffusion_models/` |
| `comfyui/trellis_2_turbo_int8_convrot.safetensors` | 5.3 GB | the same, int8 (the same quantiser and layout as Comfy-Org's `trellis_2_int8_convrot`) | ComfyUI `models/diffusion_models/` |
| `pipeline.json` + `ckpts/` | 16.2 GB | the original TRELLIS.2 layout, with our sampler defaults | `trellis2`, `voyager-trellis` |
| `workflows/*.json` | | ComfyUI workflows (API format) with the Turbo settings | ComfyUI |
| `ATTRIBUTION.md`, `rc2_build_check.json` | | where each stage comes from; the build check (key and shape match, per-stage identity vs the original) | |

What changed and what didn't:

| stage | in this release | sampler |
|---|---|---|
| sparse structure flow | **the original, unchanged** | 12 steps, CFG 7.5 (the original's default) |
| 512 shape flow | **ours:** distilled to 4 steps, CFG-free | 4 steps, CFG 1 |
| 1024 shape flow | **SMD-TRELLIS.2** 4-step shape LoRA, merged | 4 steps, CFG 1 |
| texture flows (512, 1024) | the original, unchanged | 12 steps (the original's default) |
| VAEs, decoders, image encoder | the original, unchanged | |

For ComfyUI, the VAEs and the image encoder come from [Comfy-Org/TRELLIS.2](https://huggingface.co/Comfy-Org/TRELLIS.2):
`trellis_2_shape_vae_bf16`, `trellis_2_texture_vae_bf16` and `dino_v3_vit_l`.

## Use it

### 1. Stock ComfyUI (no custom nodes)

Requires ComfyUI **0.45.5 or newer** (native TRELLIS.2 support).

1. Put `trellis_2_turbo_bf16.safetensors` in `ComfyUI/models/diffusion_models/`. Put the two VAEs from
   Comfy-Org/TRELLIS.2 in `models/vae/` and `dino_v3_vit_l.safetensors` in `models/clip_vision/`.
2. Open `workflows/trellis2_turbo_stock_nodes_api.json` (or Comfy's TRELLIS.2 template) and select our file in
   **Load Diffusion Model**.
3. Set both **shape** `KSampler`s (512 and 1024) to **steps 4, CFG 1.0**. Leave the **sparse-structure** `KSampler`
   (12 steps, CFG 7.5, with its `CFGOverride` / `RescaleCFG` nodes) and the **texture** `KSampler` (12 steps, CFG 1)
   at the template defaults. Our workflow already has these settings.

The sampler settings live in the workflow, not in the file. Our weights in an unchanged template still give correct
output, just at the original's step counts.

The native GLB export dominates the stock workflow. Swapping weights alone gives no per-asset speedup here.
Use the Voyager node pack with VoyagerFastExport for the results above.

### 2. Our ComfyUI nodes (variations, refine, fast export)

```
cd ComfyUI/custom_nodes
git clone https://github.com/voyager-so/comfyui-voyager-trellis
pip install -r comfyui-voyager-trellis/requirements.txt
```

- **Voyager TRELLIS.2 Variations:** image → N previews in one batch, with a labelled preview grid. Empty samples are
  dropped instead of failing the batch.
- **Voyager TRELLIS.2 Refine → GLB:** the picked variation → 1024 cascade → texture → textured GLB.
- **Voyager Fast GLB Export:** replaces the 7-node native export chain and accounts for most of the speedup. It uses no
  NVIDIA non-commercial code (no nvdiffrast, nvdiffrec or cuBVH).

The nodes take the stock loaders' outputs, so they work with this file and with Comfy-Org's.
`workflows/voyager_variations_refine_api.json` wires them up.

### 3. Python / CLI

```bash
# TRELLIS.2's code and CUDA extensions first: github.com/microsoft/TRELLIS.2 (setup.sh); `trellis2` must be importable
pip install "voyager-trellis[export] @ git+https://github.com/voyager-so/voyager-trellis"
voyager-trellis generate chair.png --variations 10 --preview --out out/chair    # grid.png + variations.pt
voyager-trellis refine --from out/chair/variations.pt --pick 3                  # textured GLB
```

```python
from voyager_trellis import TrellisTurbo
tt = TrellisTurbo.from_pretrained("voyager-so/TRELLIS.2-Turbo")
vs = tt.variations("chair.png", n=10)
vs.grid_image().save("grid.png")
tt.refine(vs, index=3, path="chair.glb")
```

`voyager-trellis` uses [BiRefNet (MIT)](https://huggingface.co/ZhengPeng7/BiRefNet/tree/ee8863f3d5a45cee9a24359528309b5b8b8ced06)
for background removal. It loads that fixed snapshot from a separate local config.

You can also use Microsoft's pipeline API with the same resolved config. Our `pipeline.json` sets 4 steps and
guidance 1 for the shape flows and keeps the original's structure and texture settings.

```python
from trellis2.pipelines import Trellis2ImageTo3DPipeline
from voyager_trellis.weights import patched_config_dir, resolve

config_dir = patched_config_dir(resolve("voyager-so/TRELLIS.2-Turbo", fallback=None))
pipe = Trellis2ImageTo3DPipeline.from_pretrained(config_dir)
pipe.cuda()
mesh = pipe.run(image)[0]
```

The release config records the BiRefNet revision alongside its model ID. Microsoft's loader reads only the model
ID, so use the pip helper above to enforce the pin through a local snapshot. DINOv3 still requires access to its
gated Hugging Face repo.

## Evaluation

Every number compares against the original `microsoft/TRELLIS.2-4B` at its default settings, with the same images,
seeds and export. Intervals are paired bootstrap 95% CIs over objects; * means the CI excludes 0.

**Google Scanned Objects:** 100 real scanned objects × 2 seeds, 1024 cascade. Metrics as in the TRELLIS papers.

| metric | TRELLIS.2-4B | **TRELLIS.2 Turbo** | Δ (95% CI) |
|---|---|---|---|
| CLIP score ↑ | 78.49 | 78.52 | +0.03 [−0.31, +0.38] |
| FD-DINOv2 ↓ | 0.1479 | 0.1473 | −0.0006 [−0.0081, +0.0056] |
| Chamfer distance ↓ | 0.0143 | 0.0144 | +0.0001 [−0.0001, +0.0002] |
| F-score @0.05 ↑ | 0.9646 | 0.9648 | +0.0002 [−0.0004, +0.0008] |
| F-score @0.02 ↑ | 0.8316 | 0.8309 | −0.0007 [−0.0074, +0.0068] |

![TRELLIS.2 Turbo vs TRELLIS.2 on Google Scanned Objects](assets/gso_gallery.png)

*Eight Google Scanned Objects, seed 11. In each row: the input, the original TRELLIS.2-4B, then TRELLIS.2 Turbo (the
files in this repo, labelled rc2). Each is rendered from the view closest to the input.*

The CIs are tight for a reason. The structure flow is the original's, so a given seed gives the same structure (and
silhouette) as the original, and only the shape refinement differs.

**Our GT shape harness:** 60 items (30 CC0 game assets and 30 synthetic buildings) × 3 seeds, 1024 cascade.

| metric | TRELLIS.2-4B | **TRELLIS.2 Turbo** | Δ (95% CI) |
|---|---|---|---|
| GT shape score, all 60 | 0.7120 | 0.7138 | +0.0018 [−0.0008, +0.0043] |
| CC0 game assets (30) | 0.6982 | 0.7011 | +0.0029 [−0.0003, +0.0064] |
| synthetic, in-style (15) | 0.7246 | 0.7250 | +0.0004 [−0.0044, +0.0048] |
| synthetic, unseen style (15) | 0.7270 | 0.7279 | +0.0008 [−0.0058, +0.0070] |

**Empty outputs and variety:** 311 inputs × 4 seeds, the variations path (structure → 512 shape → decode).

| metric | TRELLIS.2-4B | **TRELLIS.2 Turbo** | Turbo / original |
|---|---|---|---|
| empty or failed outputs | 0 / 1,244 | 0 / 1,244 | |
| structure variety (pairwise occupancy IoU, lower = more varied) | 0.4352 | 0.4350 | 1.00 |
| 512 shape variety: Chamfer / 1 − F@1% / 1 − IoU (higher = more varied) | 0.0455 / 0.6280 / 0.9216 | 0.0457 / 0.6219 / 0.9204 | 1.00 / **0.99*** / 1.00 |
| texture | | identical weights | 1 |

The 1 − F spread is 1% lower, which is significant at this sample size. The Chamfer and IoU spreads are unchanged.

**Compared with other fast image-to-3D models** (internal evaluation, 30 GSO objects that every model produced, seed
11, one H100; sampling time excludes export):

| model | licence | CLIP ↑ | Chamfer ↓ | F@0.02 ↑ | sampling s |
|---|---|---|---|---|---|
| TRELLIS.2-4B | MIT | 76.34 | 0.0139 | 0.8472 | 9.1 (textured) |
| **TRELLIS.2 Turbo** | MIT | 77.21 | 0.0142 | 0.8332 | 4.4 (textured) |
| SMD-TRELLIS.2 (shape + texture LoRAs) | MIT | 76.35 | 0.0139 | 0.8485 | 4.1 (textured) |
| Hunyuan3D-2 Turbo | Tencent community | – | 0.0132 | 0.8324 | 1.4 (shape only) |
| Hunyuan3D-2mini Turbo | Tencent community | – | 0.0145 | 0.7949 | 1.4 (shape only) |

On 30 objects, the differences between the TRELLIS.2 rows are within noise. The paired 100-object GSO table above is
the quality claim.

## Speed

**ComfyUI v0.45.5.** The benchmark at the top of this card compares stock TRELLIS.2 (Comfy-Org’s bf16 weights, native nodes and native export) with Turbo bf16 weights and the Voyager node pack including VoyagerFastExport.
Each row reports median wall time and median output triangle count over nine warm runs per workflow. Speedup divides the unrounded stock median by the Turbo median. We generated one textured GLB per prompt from three images with three seeds each, matched across workflows. Timing starts immediately before submitting the prompt and ends at ComfyUI’s completion event. We checked every GLB on disk. The speedup includes export and applies to the complete workflow.

**Python package.** With the same exporter for both models, the weights alone give about a 1.3–1.5× speedup per asset on H100.

The undistilled structure and texture flows are now most of the sampling time. Distilling them without a quality loss
is the next release's target.

Not measured: consumer GPUs (the L40S is our closest proxy). VRAM is about 18 GB peak with all models resident, and
`--low-vram` in the pip package trades speed for a much lower peak.

## How it was made

- **Sparse structure:** the original flow, unchanged. Our 4-step structure student passed our shape harness, but it
  lost about 0.7 CLIP points on realistic held-out objects and on GSO, and retraining it on 34K extra realistic
  samples didn't fix that. So this release keeps the original structure flow. A faster structure stage is the v1.1
  item.
- **Shape 512:** guidance- and step-distilled to 4 CFG-free steps. It is a full fine-tune that regresses the student
  onto the teacher's 4-step segment velocities, from 4,756 teacher trajectories.
- **Shape 1024:** the SMD-TRELLIS.2 4-step shape LoRA (rank 128), merged into the weights.
- **Texture:** unchanged.

## Limitations

- The same failure modes as TRELLIS.2: single objects only, invented back sides, and thin structures and text can
  break.
- The structure and texture flows are unchanged. The full speedup requires the Voyager node pack with VoyagerFastExport.
- ComfyUI's native model has no 512 texture slot, so the ComfyUI file carries only the 1024 texture flow, as
  Comfy-Org's file does. The original layout includes both.
- Shape variety at 512 is within 1% of the original's (see above).
- First run of the pip package on a fresh machine: TRELLIS.2's FlexGEMM decoders autotune and compile their kernels.
  In our clean-install test on an H100, the first 10 previews plus refine took a few minutes beyond the weight load;
  later batches skipped that setup. ComfyUI's decoder has no such cost.
- Not evaluated on Toys4K.

## Licence and dependencies

- **These weights: MIT**, like TRELLIS.2. The merged 1024 stage comes from SMD-TRELLIS.2, whose weights are released
  under MIT (its bundled inference code is Apache-2.0; we don't ship it).
- **Image encoder: DINOv3** (`facebook/dinov3-vitl16-pretrain-lvd1689m`; `dino_v3_vit_l.safetensors` in Comfy-Org's
  repack). TRELLIS.2 and this model need it at inference time. It is **not** included here and is covered by Meta's
  **DINOv3 License**, not MIT. Review and accept that licence on its model page before you download it.
- **Background removal** uses BiRefNet (MIT) in the release config and Python package. The ComfyUI workflows use
  the input image's mask with `ImageCropToMask`.
- **Our fast export** (ComfyUI nodes, pip package) is MIT and uses no NVIDIA non-commercial code.

## Credits

- **TRELLIS.2** by Jianfeng Xiang, Xiaoxue Chen, Sicheng Xu, Ruicheng Wang, Zelong Lv, Yu Deng, Hongyuan Zhu, Yue Dong,
  Hao Zhao, Nicholas Jing Yuan and Jiaolong Yang (Microsoft): the architecture, the original weights and every
  unchanged stage.
- **SMD-TRELLIS.2** by Jiawei Zhang, Ziyu Wan, Nanye Ma, Long Zhao, Dong Chen, Hongyu Liu, Qifeng Chen and Dongdong
  Chen: the 1024 shape stage is their 4-step shape LoRA
  ([zjwfufu/SMD-TRELLIS.2](https://huggingface.co/zjwfufu/SMD-TRELLIS.2) @ `b5671808`, MIT;
  paper: *Simplifying and Improving On-Policy Distillation for Few-Step Diffusion*,
  [arXiv:2610.18472](https://arxiv.org/abs/2610.18472); code: [github.com/zjwfufu/SMD](https://github.com/zjwfufu/SMD)).
  Thank you: this stage is their work.
- **Comfy-Org** for the native TRELLIS.2 support in ComfyUI and the single-file layout we match.

## Citation

If you use this model, please cite TRELLIS.2 and SMD:

```bibtex
@article{xiang2025trellis2,
  title   = {Native and Compact Structured Latents for 3D Generation},
  author  = {Xiang, Jianfeng and Chen, Xiaoxue and Xu, Sicheng and Wang, Ruicheng and Lv, Zelong and Deng, Yu and
             Zhu, Hongyuan and Dong, Yue and Zhao, Hao and Yuan, Nicholas Jing and Yang, Jiaolong},
  journal = {Tech report},
  year    = {2025}
}

@article{smd,
  title   = {Simplifying and Improving On-Policy Distillation for Few-Step Diffusion},
  author  = {Jiawei Zhang and Ziyu Wan and Nanye Ma and Long Zhao and Dong Chen and Hongyu Liu and Qifeng Chen and
             Dongdong Chen},
  journal = {arXiv preprint arXiv:2610.18472},
  year    = {2026}
}

@misc{voyager2026trellis2turbo,
  title        = {TRELLIS.2 Turbo},
  author       = {{Voyager}},
  howpublished = {\url{https://huggingface.co/voyager-so/TRELLIS.2-Turbo}},
  year         = {2026}
}
```

---

Made by [Voyager](https://voyager.so) ([Hugging Face](https://huggingface.co/voyager-so)).
