# Does the texture move?

Open [index.html](index.html) to compare methods on the same decoded pictures. An original synthetic reading room supplies the moving camera and the shutter timing. This test does not reproduce an earlier image-to-image job. The measurement isolates how an initial random field or an edited signal is carried between frames. No private client media, external video, identity, music or trained weights are in this archive.

## Short answer

Track detail with the surface. Where there is a calibrated plane or a reliable depth map, use the camera to look up material coordinates. Otherwise estimate motion between the original frames and validate it in both directions. Invalidate history at cuts or uncertain matches. Inspect the result at full size for lost contrast, trails, changing grain and new surfaces. A deterministic seed alone only identifies a sequence of random draws. It cannot identify where a moving object was.

For this slide, the calibrated plane was strongest at a one-frame lag among methods without access to the true depth that passed the follow-up checks. The stereo reprojection was strongest at 12 and 48 frames. A blend of optical and geometric motion performed worse than the simpler stereo method at both longer separations. The reference using the renderer’s true depth was steadier still. Do not assume this order applies to faces, hands, moving lights, focal changes, scene cuts or uncalibrated footage.

## The public workflow reviewed

At revision [4bb1fbb8](https://github.com/Scholar01/sd-webui-mov2mov/blob/4bb1fbb8bc848d47a3f41711e0839a5c6e5845f5/scripts/mov2mov.py#L73-L114), Mov2Mov resolves a seed before the ordinary loop. Each step supplies the current source frame. A separate script runner can change that behavior. [The keyframe branch](https://github.com/Scholar01/sd-webui-mov2mov/blob/4bb1fbb8bc848d47a3f41711e0839a5c6e5845f5/scripts/mov2mov.py#L117-L199) follows a different path. The [AUTOMATIC1111 host](https://github.com/AUTOMATIC1111/stable-diffusion-webui/blob/82a973c04367123ae98bd9abdf80d9eda9b910e2/modules/processing.py) resolves an unspecified seed to a concrete value. The code does not tell us which settings were active for a past job.

The [frame reader](https://github.com/Scholar01/sd-webui-mov2mov/blob/4bb1fbb8bc848d47a3f41711e0839a5c6e5845f5/scripts/m2m_util.py#L48-L80) uses a floor-divided stride and a one-based counter. A 30 fps source sampled for 24 fps yields a stride of 1. Saving 120 images at 24 fps then lasts five seconds. [The timeline selector](fps_plan.py) samples presentation timestamps and chooses the earlier frame at a tie. A frame plan and the rendered output are separate deliverables. The test covered [76 duration and rate combinations](Timing.csv), including fractional rates. The original stride exceeded the duration tolerance of one output interval in 48 cases. The new method passed all 76 plus 180 independently checked irregular sequences. The script is a picture selector. An editor still needs to preserve or explicitly retime any permitted audio separately.

## Trial design

We decoded 96 frames of the four-second synthetic rail move at 384 × 216. Each grayscale signal is the weighted sum of the three display channels, centered at 125 and divided by 55. The local Mineral v1 network was trained from scratch on 256 synthetic texture fields. A one-step velocity denoiser uses a periodic five-by-five patch and a noise angle of 0.7 radians. This is a small controlled test using the existing 1,240-parameter checkpoint. The original validation set was regenerated and the three denoising errors matched within 0.000002. The weights remain in the originating project. The [replay report](replay.json) records the digest and measurements. This does not benchmark Stable Diffusion.

The first seven methods were specified before the first pass. Two seeds were planned and one reserve seed was added before the remaining checks. After observing the first seed we added five more methods, clipping and detail checks, and diagnostic limits for extreme changes. They are exploratory. Read [protocol.md](protocol.md) and [followup.md](followup.md) for the sequence and thresholds. The three seeds are 37061, 92841 and 146759. They use a shared scene. They are not three independent films.

The displayed comparison sheets use seed 37061. Each window on a sheet is sampled from the same decoded picture. The colors use one shared display palette. The 36 per-seed rows are in [Conditions.csv](Conditions.csv). The [aggregated scores](measured.json) use the 32-bit floating-point signals before clipping, color display and lossy video encoding.

## How movement is scored

The edit residual at a pixel is its processed value minus its source value. We use independent camera positions, visible object IDs and depth from the original renderer to map that surface into an earlier view. We reject locations near the frame boundary, at an object mismatch, with a depth difference over four centimetres or with a round trip error over 0.3 pixels. A three-by-three erosion further excludes uncertain matches. The retained area was 63.9% at one frame, 61.3% at 12 and 50.2% at 48. There are no scores for hidden regions.

For each method and seed we average absolute residual change over matched pixels. Dividing by the edit's overall root mean square gives the normalized score. Lower means less drift on these matched surfaces. The formula can favor a method with a few extreme pixels. This is why the sheet also shows raw change, clipping and a separate sharpness diagnostic. The 99.9th percentile of absolute residual for the recursively warped noise reached 5.41 signal units on average, compared with 1.41 for the fresh control. Its low normalized score alone would have been misleading.

At a 12-frame separation, fresh noise gave 0.940, screen-fixed noise 0.940, chained flow coordinates 0.469, the median plane 0.397, the stereo estimate 0.372, and the known surface 0.157. The stereo method uses a measured 1.12 m baseline, known field of view, estimated positions and multi-baseline disparity. Its fallbacks are the median foreground-independent training depth. Motion-only methods receive no rendered depth information. The two keyframe directions blend residuals sampled at intervals of eight frames. That branch uses a current-frame fallback, so it does not estimate the savings of processing only the keyframes.

The reference and some coordinate methods normalize bilinear interpolation weights for their originally independent noise inputs. This does not guarantee independent spatial draws under repeated reuse. The separate ComfyUI node uses a one-to-one match policy with fresh noise for unmatched samples. It has its own tests and is not the stereo method measured here.

## Related approaches

- [Rerender A Video](https://arxiv.org/abs/2306.07954) couples controlled keyframe generation with propagation to other frames. Our residual test uses no pretrained video editor.
- [TokenFlow](https://arxiv.org/abs/2307.10373) reuses corresponding diffusion features. That intervention occurs inside the model.
- [FLATTEN](https://arxiv.org/abs/2310.05922) uses optical-flow paths in attention. A bad correspondence can align unrelated patches.
- [CoDeF](https://arxiv.org/abs/2308.07926) separates a canonical representation and its time-dependent deformation. A second layer may be necessary after an occlusion.
- [Go with the Flow](https://arxiv.org/abs/2501.08331) describes motion-aware noise and model adaptation. Simple repeated resampling of an image-plane texture does not implement that method.

The [cut controls](controls.json) have known edit boundaries. The motion mask accepted 90.3% of a similar-looking cut and 4.8% of a very different cut without an explicit reset. The reset test set the history to zero in both cases. No automatic cut detector was trained.

## Using the files

Python 3.10 or later with no third-party imports is sufficient to run python3 verify.py for record and clock checks. The compressed demo files are silent H.264. The small clock module can be copied independently. The more extensive renderer, model replay and analysis source stay with the original private project. No subscription, external worker or posted experiment is needed to read the report.
