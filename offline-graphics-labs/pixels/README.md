# How sharp is too sharp?

Start with [the pixel comparison](index.html) or [the stereo mesh builder](mesh.html). Extract the entire archive to a folder. These pages run locally. The browser does not need to upload a recording or retrieve a model. The mesh preview uses Three.js r188, WebGL 2 and local decompression. The pixel comparison uses ordinary Canvas 2D. All illustrations, pictures and meshes come from the original Reading Room experiment.

## Two different questions

**Image sampling.** We rendered the original scene with one primary camera ray per pixel on grids of 768 × 432, 1536 × 864 and 3072 × 1728. The larger grids were reduced using an average in approximate linear light. Each output value then represents four or sixteen primary rays. The comparison includes new sample positions, shading noise and procedural texture detail as well as geometry. The reference still has finite resolution. It is not a measurement of optical ground truth.

Each output pixel in the stereo experiment has a different meaning. **Mesh coverage.** A camera angle known to the renderer can reveal a wall hidden in the original recording. A depth mesh can only draw what the source represents. Its coverage is the sum of fractional coverages divided by the number of output pixels. Missing regions use a checkerboard for inspection. Partially covered pixels have intermediate alpha. The camera has the original 73° field of view and a measured 1.12 m horizontal rail. The 22, 44 and 16.5 cm offsets are measured beyond the end of the rail.

## What survived the tests

| Offset beyond filmed positions | One ray, mean RGB error | Four rays, mean RGB error | Change |
| --- | ---: | ---: | ---: |
| 22 cm | 2.777 | 1.485 | 46.5% less |
| 44 cm | 2.667 | 1.401 | 47.4% less |
| 16.5 cm | 2.749 | 1.498 | 45.5% less |

The units are absolute levels per channel on an 8-bit RGB display. Lower is better. The four-sample image with no extra sharpening won the overall and edge-only comparisons at all three viewpoints. A positive result here would not be evidence for a particular graphics driver or model. These are controlled tests of this room and these specific filters. The edge mask uses a Sobel magnitude above 0.20 on the 16-sample reference. The four-sample images use an exact box footprint over the high-resolution grid. Each input channel is squared before averaging, then square-root encoded. The original renderer uses a highlight shoulder before display encoding.

[78 filter settings](Filters.csv) cover the three views, two grids and 13 treatments per grid. We used a 5 × 5 Gaussian kernel with sigma 0.86 for the unsharp mask. The bounded variant clamps to the original 3 × 3 neighborhood. The edge-aware variant changes linear brightness, suppresses gain near strong gradients and clamps to the same neighborhood. We measured all four positive gain settings. We retained an unaltered baseline for each grid. The bounded methods still increased mean error in these tests. The [12 synthetic checks](Ringing.csv) show why strong contrast alone can be misleading. At gain 0.75 the unbounded pass extended about 59.25 levels beyond a step on a nominal 0–255 scale, measured before final clipping.

## Eight estimates and 30 mesh exports

The source slide was decoded at 768 × 432. We used three different earlier views with the last frame, checked disparity in both directions, and kept the estimates in camera-depth metres. Every map was rounded to the nearest millimetre before this downstream comparison.

- The single baselines start at frames 47, 64 and 76. A longer baseline is valuable for depth precision when the views can still be matched. In this shot, it also left a larger fraction without support.
- **Any valid depth** uses the median wherever even one estimate exists. **Two or more** requires two estimates and keeps a median. **Closest pair** averages two estimates if their relative jump is at most 5%. **Agreement within 5%** uses all three when they agree and falls back to the closest pair. **Inverse-depth vote** combines values only when two or more round to the same bin of width 0.02 inverse metres.
- The [depth comparison](Estimates.csv) includes all eight. The mesh builder uses five of them with two grid spacings and three limits, for 30 total. It keeps the original image as an embedded PNG, indexed triangles, one UV per vertex and an unlit material. All geometry is in a local Y-up metric frame. It cannot represent unseen backs, material normals or collision volumes.
- For each candidate grid cell we favor the diagonal with the smaller absolute depth difference, unless that would cross unsupported corners. We drop triangles where a vertex is missing or the maximum depth exceeds the minimum times one plus the tolerance. At stride three all intervening sample centers inside the triangle also need depth. Islands are connected by shared vertex indices. The count of dangerous faces uses an independent depth jump over 10% at reference vertices. No gate can prove a topologically closed result from a single image.
- All 30 choices exported from the browser. A second decoder verified container sizes, accessors, projection, index bounds, the cutoff and exact embedded texture bytes. [Khronos validation](khronos.json) reported zero errors and warnings. Each file had one informational note about the 768 × 432 texture, which is not a power of two. See [the hashes and counts](mesh-exports.json). The initial film mesh was exported with single-precision depth decisions. Double-precision comparison of the rounded inputs gives two additional faces at its 5% threshold in the explorer. In the coarse version the additional support check removes faces across missing pixels.

## Comparing raster output

The independent C++17 rasterizer uses perspective-correct source projection, subpixel coverage, a depth buffer and linear-light interpolation of the original texture. At 22 cm the 18 mesh and sample combinations had 133,134 fully covered pixels in common. The error comparison uses that intersection. At four samples, taking any valid depth covered 73.95% of the target and scored 6.701 average RGB error. The two-or-more median covered 56.68% at 6.864. The inverse-depth vote reached 48.84% and scored 6.947. The wider estimate gained coverage but retained a larger share of triangles crossing actual depth discontinuities. The camera-offset ranking can differ from the depth-at-source ranking.

[54 rasterizations](Raster.csv) cover six meshes, three camera offsets and three sample counts. The original frontal camera reproduces each covered source pixel exactly at one sample. Drawing the triangles in reverse order also reproduced every checked pixel, including fractional alpha, at the 22 cm offset. The 16-sample version here draws the mesh. The scoring reference draws the complete original geometry. The error column relative_to_16_mae isolates a different comparison against the same mesh at its densest sampling.

## Reproduction

Run python3 verify.py after extraction to check local measurement integrity. The complete offline HTML contains the geometry builder. The source folder includes the exact processing functions, reference renderer, inputs, motion calibration, original movie, CPU rasterizer and support notes. Use the accompanying build instructions in source/REBUILD.md to regenerate measurements. The render is CPU-intensive. Do the work in a writable copy. The downloadable browser meshes are created on demand. The viewing angle, point and wireframe controls do not alter an exported asset.

For background, [Blender’s sampling documentation](https://docs.blender.org/manual/en/5.4/render/eevee/render_settings/sampling.html) and [AMD’s contrast-adaptive sharpening notes](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/contrast-adaptive-sharpening/) describe related production methods. Our local filters were independently implemented and do not measure the performance of either package. [Three.js license](LICENSE-three.txt).
