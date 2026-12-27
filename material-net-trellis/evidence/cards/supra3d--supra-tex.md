---
pipeline_tag: image-to-3d
language:
  - en
tags:
  - 3d
  - pbr
  - texture-generation
  - supra-tex
  - safetensors
---

# SUPRA-Tex: 3D Generation with Super-Aligned Texture

**ICLR 2027**

[Project Page](https://supra-3d.github.io/supratex/) · [Paper](https://arxiv.org/abs/2610.22352) · [Code](https://github.com/Supra-3D/SUPRA-Tex) · [Demo](https://huggingface.co/spaces/UniLat3D/Supra-Tex) · [Colab](https://github.com/chensjtu/SUPRA-Tex-Colab)

Official model weights for SUPRA-Tex, which generates textured, relightable 3D
assets from a single image while keeping the texture aligned with that image.

## Models

| Model | Contents |
| --- | --- |
| [3D Completion](https://huggingface.co/supra3d/supra-tex/tree/main/completion) | 2.1B-parameter material completion model, FP32 (8.38 GB) |
| [Material Adapter](https://huggingface.co/supra3d/supra-tex/tree/main/material) | Qwen-Image-2.1 adapter that predicts albedo, metallic, and roughness maps, FP32 (134 MB). **Built with Qwen.** |

`completion/denoiser_step0030000.safetensors` is the default completion checkpoint.
The two sharded `model-*.safetensors` files are an earlier release, kept as a fallback.

## Usage

These weights load with the [SUPRA-Tex code](https://github.com/Supra-3D/SUPRA-Tex).
Install it by following the
[installation guide](https://github.com/Supra-3D/SUPRA-Tex/blob/main/docs/installation.md),
then prepare the models and run the bundled example:

```bash
hf auth login
python scripts/prepare_models.py
python scripts/check_runtime.py
python scripts/run_example.py --output outputs/spiny_whelk_shell.glb
```

The script also downloads the external models that the pipeline uses, listed in
[`pipeline.json`](pipeline.json). One of them,
[DINOv3](https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m), requires
access approval from Meta.

To texture an existing mesh, only the completion model and the TRELLIS.2 VAEs are needed:

```bash
python texturing.py --pipeline supra3d/supra-tex --output outputs/pitcher_plant_textured.glb
```

See [model weights](https://github.com/Supra-3D/SUPRA-Tex/blob/main/docs/weights.md)
for file layouts and local overrides.

## License

Each component has its own terms: see [completion/LICENSE](completion/LICENSE),
and [material/LICENSE](material/LICENSE) with its [Notice](material/Notice).
External models keep their own licenses.

## Citation

```bibtex
@inproceedings{yang2026supratex,
  title     = {{SUPRA-Tex}: 3D Generation with Super-Aligned Texture},
  author    = {Yang, Chen and Fang, Jiemin and Meng, Fanpeng and Huang, Zihao
               and Pang, Jichen and Wu, Guanjun and Bao, Zhikuan and Tian, Qi},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2027},
  url       = {https://arxiv.org/abs/2610.22352}
}
```
