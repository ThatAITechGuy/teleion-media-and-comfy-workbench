---
tags:
  - ultratex
  - 3d
  - texture-generation
  - physically-based-rendering
  - pbr
thumbnail: https://jingzhi03.com/assets/images/teasers/ultratex.jpg
---

# UltraTex: Aligning Physical Knowledge for High-Fidelity PBR Texture Generation

SIGGRAPH Asia (TOG) 2026

[Jingzhi Bao](https://jingzhi03.com/), [Xiaohe Ma](https://xiaohema98.com/), [Hong Li](https://luh1124.github.io/hongli.github.io/), [Yuanming Hu](https://yuanming.taichi.graphics/), [Xiaoguang Han](https://gaplab.cuhk.edu.cn/)  

[![Project Page](https://img.shields.io/badge/Explore-Project%20Page-6f63d9?style=flat-square)](https://ultratex.vercel.app/)
[![Video](https://img.shields.io/badge/Watch-Video-c78b1e?style=flat-square)](https://jingzhi03.com/watch/ultratex)
[![Code](https://img.shields.io/badge/GitHub-Code-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/ZqlwMatt/UltraTex)
[![Interactive Viewer](https://img.shields.io/badge/Demo-Interactive%20Viewer-168f91?style=flat-square)](https://ultratex-dev.vercel.app/)


## Model description

UltraTex is a method for high-fidelity physically based rendering (PBR) texture generation for 3D assets. It focuses on aligning physical knowledge to generate detailed surface textures, with **albedo, metallic, and roughness** channels for rendering workflows.

<div style="line-height: 0;">
  <img src="assets/ultratex-hero.jpg" width="1000" style="display: block; margin: 0;" alt="A detailed scene rendered with UltraTex-generated materials.">
  <img src="assets/pbr-showcase.jpg" width="1000" style="display: block; margin: 0;" alt="UltraTex-generated PBR materials rendered in Blender, with material-channel views on the right.">
</div>

## Usage

The model weights are organized as follows:

```text
UltraTex/
├── UltraTex-MV-Albedo/
│   ├── scheduler/
│   ├── transformer/
│   └── vae/
├── UltraTex-MV-MR/
│   ├── Qwen3.5-9B/
│   ├── scheduler/
│   ├── transformer/
│   └── vae/
├── UltraTex-SR/
│   ├── 4x-upscaler-lite/
│   ├── 2x-RealESRGAN/
│   ├── dit_bf16/
│   ├── dit_fp8_e4m3fn/
│   └── vae_pruned_fp16/
└── UltraTex-Converter-Normal/
```

The four components handle multi-view albedo generation, multi-view metallic/roughness generation, texture super-resolution, and normal-map conversion, respectively. The tree shows the main directories; keep all accompanying configuration and weight files.

## Evaluation

UltraTex outperforms all evaluated baselines in arena ratings and pairwise preference comparisons.

![UltraTex evaluation results](assets/evaluation.png)

## License

The model license is not yet specified. Project figures carry the website's [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) notice; see [asset sources](assets/SOURCES.md) for attribution.
