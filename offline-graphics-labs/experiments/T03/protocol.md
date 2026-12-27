# T03 · A descent over a sampled surface

## Inputs and independent variable

Use a 513 by 513 point window from columns 180 through 692 and rows 375 through 887 of the pinned N51 W117 Copernicus GLO-90 surface (inclusive, zero based). The source uses point samples, with origin 117° W, 52° N. Verify the exact GeoTIFF scale, tie point, point-sample flag and digest. Keep the source window fixed. Use a local tangent-plane approximation with WGS84 radii at the midpoint and exact angular spacing. The values are elevations above the source datum. They are neither survey control nor a trail guide.

Build a five-level quadtree. Every tile has 33 by 33 samples with shared endpoints. Store unsigned 16-bit decimetres in little-endian order. Estimate geometric error as maximum absolute vertical deviation from the two triangles in each grid cell across all source samples, raised to the maximum of child errors if necessary. The screen-space estimate is vertical sample error times pixel focal length divided by minimum camera distance to the tile’s box. Refine at or above the threshold. Compare 16 and 8 pixel thresholds on the same descending camera and 1,600 by 900 output with a 54 degree vertical field of view. All positions are in metres and the camera looks directly down. No off-axis, dynamic-error or cache-pressure optimization is used. A leaf cannot refine further.

## Primary test

Choose the highest sample in each of 10 fixed rectangles in the central 120 by 96 samples. The sites are deterministic surface details, not named or independently surveyed landmarks. Render an annotation only if the projected point is in the view, the tile needed to cover it is present and the interpolated height is within 12 metres of that point at full resolution. This is a practical readiness criterion for a height-based label. It does not assert that the human eye can resolve a distant peak or that a particular engine emits a frame at a given time.

Descend exponentially from 96,000 m to 14,500 m above the elevation datum over 240 frames, indexed 0 through 239. Request parent data first, then all four siblings before refinement. Hold the full footprint in scope so every group is treated alike. Wait for all required data in each frame of the primary test. Repeat three times per policy with a new empty client cache and an in-memory HTTP server on loopback, logging actual response body bytes. Compare the first frame each label is eligible. Do not substitute the last frame when a detail never becomes eligible. Reject a claim of earlier readiness if none qualifies earlier. Report delayed, unchanged and unobserved markers, final tile count, and how much data was consumed.

## Stress test

Limit the receiver to four payloads per frame including the root. Split one ready parent at a time, highest projected error first. Compare against the same 16 and 8 pixel thresholds. Check consistency between cold runs and screening masks against the high-detail reference. Count HTTP body bytes only. Results are for this independent, synchronous toy client. Browser cache, wall time, CesiumJS rendering, sensor accuracy, frame rate and online tile service performance remain outside the test.
