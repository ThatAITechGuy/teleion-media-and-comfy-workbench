---
license: apache-2.0
tags:
- comfyui
- diffusion-single-file
base_model:
- huawei-bayerlab/marigold-v2-0
- Qwen/Qwen-Image-Edit-2509
pipeline_tag: image-to-image
---

# Comfy Tatami

<img src="examples/hero_banners/cliff_rock_hero_banner.png" alt="Comfy Tatami">

Comfy Tatami turns a texture image into PBR material maps: basecolor, normal, height, roughness, and ambient occlusion. It is a set of five LoRAs, one per map. Each LoRA was fine-tuned based on [Marigold v2](https://huggingface.co/huawei-bayerlab/marigold-v2-0) LoRAs for Qwen-Image-Edit-2509.

Place the files in the following folders:

```text
📂 ComfyUI/
└── 📂 models/
    ├── 📂 diffusion_models/
    │   └── qwen_image_edit_2509_int8_convrot.safetensors
    ├── 📂 embeddings/
    │   ├── marigold_v2_albedo_conditioning.safetensors
    │   ├── marigold_v2_depth_conditioning.safetensors
    │   └── marigold_v2_normals_conditioning.safetensors
    ├── 📂 loras/
    │   ├── comfy_tatami_ao.safetensors
    │   ├── comfy_tatami_basecolor.safetensors
    │   ├── comfy_tatami_height.safetensors
    │   ├── comfy_tatami_normal.safetensors
    │   └── comfy_tatami_roughness.safetensors
    └── 📂 vae/
        ├── marigold_v2_albedo_vae.safetensors
        ├── marigold_v2_depth_log_stage2_vae.safetensors
        └── marigold_v2_normals_vae.safetensors
```

## Models

Use each LoRA in place of a Marigold v2 LoRA, with the VAE and conditioning of its base task.

| Map               | LoRA                                 | Embeddings                                     | VAE                                            |
|-------------------|--------------------------------------|------------------------------------------------|------------------------------------------------|
| AO                | `comfy_tatami_ao.safetensors`        | `marigold_v2_depth_conditioning.safetensors`   | `marigold_v2_depth_log_stage2_vae.safetensors` |
| Basecolor         | `comfy_tatami_basecolor.safetensors` | `marigold_v2_albedo_conditioning.safetensors`  | `marigold_v2_albedo_vae.safetensors`           |
| Height            | `comfy_tatami_height.safetensors`    | `marigold_v2_depth_conditioning.safetensors`   | `marigold_v2_depth_log_stage2_vae.safetensors` |
| Normal            | `comfy_tatami_normal.safetensors`    | `marigold_v2_normals_conditioning.safetensors` | `marigold_v2_normals_vae.safetensors`          |
| Roughness         | `comfy_tatami_roughness.safetensors` | `marigold_v2_albedo_conditioning.safetensors`  | `marigold_v2_albedo_vae.safetensors`           |

## Training

All five LoRAs share these training settings:

- **Input:** a 2048px top-down render of each material, made in Blender. Training uses a random native 1024px crop, with random flips and 90° rotations.
- **Data:** 3,543 Quixel Megascans materials and 2,869 MatSynth materials.
- **Optimization:** LoRA rank 128 on a 4-bit base model, batch size 1, learning rate 5e-5 with 100 warmup steps, then linear decay to 5e-6.

Each LoRA starts from the released Marigold v2 LoRA of its base task:

- **Ambient occlusion:** the depth LoRA (Log-stage2). Losses: L1 on the albedo (weight 1), image gradient (1.74), and DINOv3 feature loss (0.2), with the AO map as a grey image. Trained over 10000 steps.
- **Basecolor:** the albedo LoRA. Losses: L1 on the albedo (weight 1), image gradient (1.74), and DINOv3 feature loss (0.2). Trained over 10000 steps.
- **Height:** the depth LoRA (Log-stage2). Trained on log height, normalized per sample. Losses: L1 (1), gradient (5), and DINOv3 (0.2). Trained over 13000 steps.
- **Normal:** the normals LoRA. Losses: L1 (1), gradient (0.75), and DINOv3 (0.2). Trained over 6000 steps.
- **Roughness:** the albedo LoRA. Uses the basecolor losses, with the roughness map as a grey image. Trained over 8000 steps.

## Dataset

The dataset used for training combines a subset subset of the [gvecchio/MatSynth](https://huggingface.co/datasets/gvecchio/MatSynth) dataset plus a subset of Quixel Megascans' material published on Fab platform (fab.com). The original search query to retrieve the material is:  [price = only show free products, publisher=Quixel Megascans](https://www.fab.com/search?listing_types=material&sellers=o-cbf5bbfdb340d6a839b5520cb31328&is_free=1).

> Epic Games has updated the license of the Quixel Megascans material to allow free, commercial and AI use. See post on [X.com](https://x.com/quixeltools/status/2118346475528994821?s=46).
>

| LoRA                     | Data                                                          |
|--------------------------|---------------------------------------------------------------|
| `comfy_tatami_basecolor` | Megascans (3,543 materials)                                   |
| `comfy_tatami_normal`    | Megascans only (3,543 materials) + MatSynth (2,869 materials) |
| `comfy_tatami_height`    | Megascans only (3,543 materials) + MatSynth (2,869 materials) |
| `comfy_tatami_roughness` | Megascans only (3,543 materials) + MatSynth (2,869 materials) |
| `comfy_tatami_ao`        | Megascans (3,543 materials)                                   |

## Examples

More examples in the folder: [examples](https://huggingface.co/Comfy-Org/Comfy-Tatami/tree/main/examples)

<img src="examples/hero_banners/magma_hero_banner.png">

<img src="examples/hero_banners/lush_hero_banner.png">

<img src="examples/hero_banners/frozen_water_hero_banner.png">

<img src="examples/hero_banners/roman_brick_wall_hero_banner.png">

## Citation

If you use Comfy Tatami in your research or products, please cite:

```bibtex
@misc{comfy2026tatami,
    author       = {Rolland, Alexis and {Comfy Org}},
    title        = {Comfy Tatami: PBR Material Estimation with Marigold V2 LoRAs},
    year         = {2026},
    publisher    = {Hugging Face},
    howpublished = {\url{https://huggingface.co/Comfy-Org/Comfy-Tatami}}
}
```

Comfy Tatami is fine-tuned from Marigold V2. Please also cite their work:

```bibtex
@article{pavlovic2026marigoldv2,
    author    = {Pavlovic, Igor and Wandel, Thiemo and Obukhov, Anton and Bartolomei, Luca and Davydov, Andrey and Tosi, Fabio and Poggi, Matteo and S{\"u}sstrunk, Sabine and Dai, Dengxin},
    title     = {Marigold V2: Revisiting Diffusion Transformers for Monocular Depth Estimation},
    journal   = {ACM Trans. Graph.},
    volume    = {45},
    number    = {6},
    articleno = {204},
    year      = {2026},
    doi       = {10.1145/3842528}
}
```

## Workflows

<table>
<thead>
<tr><th align="center" valign="middle" style="text-align:center;vertical-align:middle">Workflow</th><th colspan="2" align="center" valign="middle" style="text-align:center;vertical-align:middle">Thumb</th></tr>
</thead>
<tbody>
<tr><td align="center" valign="middle" style="text-align:center;vertical-align:middle"><a href="https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_tatami_i2mat.json">Comfy Tatami: Image to Material</a></td><td align="center" valign="middle" style="text-align:center;vertical-align:middle"><a href="https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_tatami_i2mat.json"><img src="https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/templates/image_tatami_i2mat-2.webp" width="200" height="200" alt="Comfy Tatami: Image to Material"></a><div align="center">Texture Maps</div></td><td align="center" valign="middle" style="text-align:center;vertical-align:middle"><a href="https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_tatami_i2mat.json"><img src="https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/templates/image_tatami_i2mat-1.webp" width="200" height="200" alt="Comfy Tatami: Image to Material"></a><div align="center">Material Preview</div></td></tr>
<tr><td align="center" valign="middle" style="text-align:center;vertical-align:middle"><a href="https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_tatami_t2mat.json">Comfy Tatami: Text to Material</a></td><td align="center" valign="middle" style="text-align:center;vertical-align:middle"><a href="https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_tatami_t2mat.json"><img src="https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/templates/image_tatami_t2mat-2.webp" width="200" height="200" alt="Comfy Tatami: Text to Material"></a><div align="center">Texture Maps</div></td><td align="center" valign="middle" style="text-align:center;vertical-align:middle"><a href="https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_tatami_t2mat.json"><img src="https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/templates/image_tatami_t2mat-1.webp" width="200" height="200" alt="Comfy Tatami: Text to Material"></a><div align="center">Material Preview</div></td></tr>
</tbody>
</table>