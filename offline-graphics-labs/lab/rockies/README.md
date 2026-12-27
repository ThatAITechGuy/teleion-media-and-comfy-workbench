# When can the map place the label?

**Applied question.** A fast descent can make a coarse surface look smooth even when a label is still well above or below its full-resolution height. Compare two detail thresholds on the same Canadian Rockies terrain.

## Result

The 8-pixel setting met the height check at seven of the ten sampled points versus three at 16 pixels. The three shared points qualified 79 or 80 frames sooner. Four extra points qualified only at the lower threshold. Three never qualified on this flight. The client received 211,266 bytes instead of 80,586, a factor of 2.62. It made 97 versus 37 local tile requests. Ten points in a single region provide a demonstration, not a universal setting.

| Site | First eligible at 16 px | First eligible at 8 px |
| --- | ---: | ---: |
| A | — | — |
| B | 167 | 87 |
| C | — | 221 |
| D | — | 221 |
| E | — | 221 |
| F | 153 | 73 |
| G | 193 | 114 |
| H | — | 181 |
| I | — | — |
| J | — | — |

An em dash means the 12 m limit was never met. The 240 frames use indices 0 through 239. The four-payload stress run produced the same eligibility masks for these points. A rule that improves the first three sites cannot be assumed to fix the full set.

## Method

Read [the plan](protocol.md). The 513 × 513 window starts at column 180, row 375 in the northwestern origin raster. Actual angular spacings differ. At the centre we used an approximate 86.85 m east-west by 92.71 m north-south tangent grid. North is up in the selection test. A point is eligible if it projects into the 1600 × 900 view and its height inferred from the loaded triangles is within 12 m of its quantized source value. This is a label-placement proxy. A screen, map, trail survey or real viewer might show something else.

The [3D Tiles specification](https://github.com/CesiumGS/3d-tiles/blob/main/specification/README.adoc) and [Cesium’s selection notes](https://cesium.com/learn/cesium-native/ref-doc/selection-algorithm-details.html) explain geometric error and screen-space refinement. This example uses an independent Python client without Cesium. It retains all visited tiles, includes out-of-view tiles in selection, and fetches child groups as a unit over loopback. It records only payload bodies. There is no geographic server, packet overhead estimate, cache-warming claim or transfer-time benchmark. The browser embeds the data to replay the recorded run. It makes no HTTP tile requests. The interactive oblique view exaggerates relief for inspection. It does not replace the measured camera.

## Reproduce

Run `python3 verify.py` in a copy of this folder to verify the recorded states offline with Python 3.10+ and the standard library. It checks 960 independent frame states against the stream and all 9,600 label errors. The client also asserts exact agreement of three independent runs for each configuration.

To rerun the whole measurement locally in a writable copy, use Python with Pillow and NumPy and supply the unmodified [Copernicus GLO-90 file](https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_N51_00_W117_00_DEM/Copernicus_DSM_COG_30_N51_00_W117_00_DEM.tif) to `python3 descent.py /path/to/file.tif`. The script checks the SHA-256 against the fixed input. It binds briefly to a local loopback address, serves only the generated binary tiles and overwrites the recorded tables. The viewer is a frozen illustration of the original run. Rebuilding the HTML uses a separate packing step.

## Source and terms

Input retrieved December 27, 2026. The original TIFF is 3,596,410 bytes. SHA-256 `ddb10850e2a485ffab5a989cd7c142baad3cb90ac2a343a148616275730c19df`. [AWS registry](https://registry.opendata.aws/copernicus-dem/) · [Copernicus data information and licence](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) · [Dataset DOI](https://doi.org/10.5270/ESA-c5d3d65).

produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

The selected elevations are a surface model. The light, colored bands, apparent snow, contour styling and tags were generated for the demonstration. They should not be interpreted as observed land cover, current snow or a navigation product.
