# A moving camera, fine geometry and a texture filter

Use the original Reading Room and the same fixed lens. Compare a camera 220 mm beyond the track, a camera 440 mm beyond it, and a new reserve view at 165 mm. Use 220 mm for method design, 440 for range, and 165 for a check after the design. These are three views of one original scene.

## T51 · Independent sampling reference

Render the original geometry at 768 × 432, 1536 × 864 and 3072 × 1728. Each pixel is its own ray. Keep six occlusion samples per ray and a fixed seed. Compare center sampling and a two-by-two box footprint to the four-by-four reference, including the effects of procedural detail, shading variation, quantization and ray edges. Average after approximately undoing the original renderer's square-root display encoding. Report RGB mean absolute error, RMSE, PSNR and the same error on edges selected only on the reference. Reject a claim for the larger footprint if it fails on either reserve view. Include a generated linear slanted edge to check ringing without textures.

## T52 · Sharpening after filtering

Hold the target, sample grid and dimensions constant. Try a fixed unsharp mask, a bounded local-contrast correction, and an edge-aware mask with explicit clamping. Predefine strength values 0, 0.25, 0.5, 0.75 and 1.0. Never select a treatment by the development image alone. Report the fraction of pixels outside the original three-by-three neighborhood and absolute error versus the high-sample target. Retain the identity setting if all changes are worse. Check a clean step edge on a neutral field and a one-pixel stripe. Do not describe ringing as extra information.

## T53 · Which measured surfaces deserve triangles?

Use the three earlier observed baselines with the same calibrated slide. Compare individual estimates, a broad union, median agreement, a range-limited consensus and a median within inverse-depth bins. Reject a mesh spanning missing support. Compare compatible triangle diagonals and relative depth jump limits at 2%, 5% and 10%. Recompute coverage, triangle, boundary and connected-component counts. Count edges spanning an actual geometry break against the withheld renderer. These checks are specific to a depth image seen from one direction. Never assert that unobserved backs are watertight.

## T54 · A controlled mesh and texture comparison

Keep raw camera calibration, material samples, lens and recording identical. Compare rasterization of the depth meshes with and without subpixel coverage. Record the number of samples, edge deficits, texture reprojection errors and number of uncovered pixels on the same view. Use common coverage, with a separate cost for additional gaps. Compare results with the complete authored geometry, a different representation. Keep one denser and one smaller mesh in the workbench. Explain why the best setting can change with distance and coverage.
