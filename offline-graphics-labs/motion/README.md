# From footage to a room

Open [index.html](index.html) locally. The six views run offline in a browser with WebGL 2. The film player can also display a flat clip without 3D acceleration. The [depth comparison](comparison.html) uses Canvas 2D and the browser’s built-in deflate decompression. [42 methods](architectures.html) connect the experiment to other techniques and public project revisions. Follow an external source link only when you want to leave the local copy.

All three video files are original synthetic footage. Each contains 96 pictures at 24 fps with no audio. The room is based on the original C++ gallery study with an additional kinetic sculpture. We used no real person, location scan, customer recording, existing game or soundtrack. A clip chosen through the viewer stays in that tab and is never sent. The file picker supports playback, spherical projection and a brightness relief. The measured point cloud, layer maps, rig and room always describe the supplied example.

## What each file contains

| File | Use | Limit |
| --- | --- | --- |
| [slide.mp4](slide.mp4) | Follow a fixed lens moving 1.12 m sideways | Known calibration and orientation |
| [pan.mp4](pan.mp4) | Turn through 18° without moving the eye | A single overscanned view was resampled |
| [sphere.mp4](sphere.mp4) | Look around a 2∶1 film of the rotating sculpture | No change in viewpoint |
| [landmarks.ply](landmarks.ply) | Inspect 508 positions and their sampled colors | Only the camera path is tested with withheld tracks |
| [motion.csv](motion.csv) | Compare all 96 camera positions against a linear motion | A position is sampled at each frame start |
| [stereo-depth.png](stereo-depth.png) | Read a 16-bit axial depth in millimetres for the last frame | Zero means no estimate |
| [Reading-room.glb](Reading-room.glb) | Import 964 original objects and one animated camera | Material response, light and shape tessellation can change across renderers |
| [4 Hz survey](survey4/index.html) and [24 Hz survey](survey24/index.html) | Orbit two separate reconstructions. Each has its own camera GLB | Their arbitrary baseline units differ from the room’s calibrated metres |
| [Layer counts](layer-counts.csv), [backdrops](backdrops.csv) and [initial comparison](projections.csv) | Recompute the summaries by viewpoint and pixel mask | Different shared masks give different averages |
| [Approaches.csv](Approaches.csv) | Find a method by stage, test, project revision or primary source | The 20 proposed experiments have no results |

The room’s coordinate frame puts its origin at the middle of the rail, 1.55 m above the floor. Positive X is image right. Positive Y is up. The camera faces negative Z. The first camera is at X = −0.56 m and the final one at +0.56 m. The film plays for 4 seconds. The last camera key is at 95/24 seconds. The model is a simplified representation of the original objects with 75 distinct mesh and material combinations, 70 material definitions and an animated perspective camera.

## Motion and calibration

We fitted 406 tracks and reserved 102. With the known direction, focal length and travel, horizontal progress at each time is the median of the per-track fractions of eventual shift. The target coordinates at the first and last frame are used for all tracks. Neither endpoint contributes an error term. The 9,588 intermediate horizontal residuals on the reserved tracks had a median of 0.251 px and a 90th percentile of 1.002 px. A constant-speed path scored 9.388 and 12.624 px. The median camera-position error against the renderer’s withheld easing curve was 0.76 mm, with a maximum of 2.22 mm after rounding up. Those results describe an intentionally clean, rectified synthetic shot.

The pan, frozen image and joined shot failed the entry criteria for distinct reasons. The join is deliberately subtle. The 90th percentile error of 4.18 px missed the 4 px cutoff even though the median was small. [See all controls](control-results.json).

For a width W and horizontal angle θ, focal length in pixels is (W/2) / tan(θ/2). In this geometry axial distance equals focal length times the supplied travel divided by horizontal disparity. This formula does not apply to a rotating camera or an arbitrary handheld take. We tested each fit against the rendered axial depth at that point in the first frame. The 359 smooth patches have a maximum depth range of 5 cm within 3 by 3 pixels. The other 149 are boundary or high-slope cases. Results are in [scores.json](scores.json).

| Lens and travel supplied | Median absolute depth error across 508 points |
| --- | ---: |
| 73°, 1.12 m | 0.77% |
| 65°, 1.12 m | 16.22% |
| 81°, 1.12 m | 13.38% |
| 73°, 1.00 m | 10.74% |

Even with the correct calibration the 90th percentile reached 19.35% across all 508 points. A small projection error can coexist with a large distance error. For the two separate sparse surveys the [graphics exporter](https://github.com/Amarel-Taylor-Scott/awesome-real-time-graphics/tree/fde0beeda3f948443a66b1320db5fe52b47ac9c4/skills/video-reference-to-threejs) used an essential matrix and PnP. The solver selected its own endpoints. These checks are internal to that path, with a different point set at each rate. Triangles interpolate between observed landmarks. Treat them as a visual aid.

## Depth and missing information

Frame 95 was matched against frames 47, 64 and 76 in both directions. A one-pixel agreement check and a two-pair minimum left 204,571 valid samples. The median absolute relative error on these samples was 1.67%. This excludes the 38.34% without an estimate. The main Three.js inspector uses millimetre depth samples and display-sized point sprites. The pixel comparison uses the saved nearest-pixel correspondences from the scoring script. The two displays have different sampling rules.

We rendered a new view at 220 mm beyond the end of the slide. Forward projection selects the closest positive depth for each pixel. Ties use a stable source index. There is no extrapolated color at empty pixels in the unfilled views. On the 53.47% of target pixels present in all five initial methods the mean absolute 8-bit RGB errors were 38.22 for an unchanged frame, 9.75 for a single plane, 6.99 for four layers, 7.71 for continuous stereo and 6.02 for renderer depth. The last result includes video compression, nearest-pixel rounding, changing illumination and sampling.

The additional study varied camera travel at five offsets. Each of the 55 comparisons uses one of ten discrete counts or the original continuous stereo map. The chart intersects all eleven masks. The interactive pair readout intersects only the chosen two masks. Four layers beat continuous stereo at 55, 220, 330 and 440 mm on pairwise shared pixels. Continuous stereo won at 110 mm. The best observed discrete counts on the 11-way mask were 12, 64, 16, 16 and 12 in ascending travel order. The experiment used one room and one camera path. It cannot justify an optimal layer count for another recording.

The backdrop fills only where the estimated rendering is empty and a single-plane sample exists. At 220 mm, coverage increased to about 96.7%. The source-type display marks these additional samples orange. Backfilling helps this shot in the mean while worsening individual pixels. Keep that mask when using an image for analysis.

## Rendering and evidence

The spherical render caches pixels outside the bounds of the rotating sculpture. It checks primary, shadow and ambient-occlusion rays. A shared acceleration tree changed traversal order for equal-distance background intersections. A test with eight 384 × 192 frames found up to six different pixels per frame. Separate trees for fixed and moving geometry removed all differences at those eight sample times. The 2048 × 1024 production render recomputed 176,920 pixels per frame after the first. The small test did not compare every full-resolution pixel against a second complete production render.

[Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) 2.0.0-dev.3.10 found no errors, warnings, informational messages or hints for the three GLBs in this study. [Validation details](validation.json) include file digests. The two camera files belong to separate subdirectories. The room contains original scene objects. It does not estimate the unseen walls from the film.

Three.js 0.188.0 was read from the npm package, checked against registry integrity metadata and included under its [MIT license](LICENSE-three.txt). [The compatibility change](https://github.com/Amarel-Taylor-Scott/awesome-real-time-graphics/pull/2) also preserves the supported r180 minified layout. These are browser runtime versions. The upstream camera exporter and the room have independent code paths. The offline exports use no account, cloud conversion or remote code.

See the separate source directory in the portable archive for the protocol, renderer, fitting and comparison programs, HTML templates and reproduction instructions. Each step is manual. No submission or scheduled process is included.
