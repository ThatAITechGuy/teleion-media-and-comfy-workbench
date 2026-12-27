# Keeping one building on both sides of 180°

These eight footprints are original, invented geometry. Five cross the 180° meridian. Three are controls. There are no real buildings or location histories in these fixtures. An international date boundary need not follow the geographic meridian. See [NOAA’s explanation](https://oceanservice.noaa.gov/facts/international-date-line.html).

## Observations

When wrapped endpoints were joined directly in a single Web Mercator plane, the longest segment was about 40,075 projected km. Cutting the five crossings as recommended in [RFC 7946 section 3.1.9](https://www.rfc-editor.org/rfc/rfc7946#section-3.1.9) kept every projected edge below 356 m in these examples. These distances use planar map units. Ground distances require a separate calculation. The largest change from the intended unwrapped projected area after cutting was 0.0000106%. The small discrepancy on oblique sides reflects inserting a geographic intersection before nonlinear projection.

The five crossing records became 11 polygon parts but retained five feature IDs. A central courtyard became two open notches, then regained its interior when displayed in a common local frame. A concave feature produced three components. A hole entirely west of the split stayed a hole. In 120 checks, winding and ring start positions did not alter the reconstructed footprints beyond tolerance. A plain building and both edge-touching controls retained their boundaries.

Each opposite pair on a synthetic cut would produce two coincident walls if each part were extruded separately. We counted seven such pairs. We removed only those internal walls. Genuine exterior walls lying on the meridian remain in the two touching controls. The final eight glTF files have 208 triangles. Their decoded, coordinate-matched edges occur in opposite directions. The unindexed vertices are not welded by the glTF file. The roof areas also match the locally scaled footprints.

## How to inspect

Use the page’s gap slider to separate the parts for inspection. Show the temporary cut walls and compare with the finished geometry. The slider creates a viewer-only offset. The downloadable meshes join the parts with the offset removed. Surface colors are an illustration. The feature-level bounding box can have an east longitude smaller than the west value under [RFC 7946 section 5.2](https://www.rfc-editor.org/rfc/rfc7946#section-5.2). Sorting those coordinates numerically can select the complementary interval around the world.

## Method and limits

For these small polygons, choose the nearest longitude branch for every subsequent vertex. Align each hole to its exterior before intersecting with the appropriate world strips. Retain polygons and discard zero-area touch results. Translate whole components to their longitude band and orient exterior and interior rings in opposite directions. Reassemble the parts near the known local centre before removing the paired cut walls. This is a controlled method for the supplied small, valid fixtures. Unsupported cases include polar polygons, intentional routes over 180°, repeated wraps, different-height neighbors, topology repair and arbitrary production imports.

Projected areas use [Web Mercator](https://proj.org/en/stable/operations/projections/webmerc.html) with a spherical radius of 6,378,137 m. The glTF coordinate frame uses east, up and south with the horizontal projection rescaled by the cosine of the fixture’s centre latitude. The object height is synthetic. Normals, volume, winding, paired coordinate edges, controls and JSON schemas were checked separately. A later [Khronos glTF Validator run](gltf-validator.json) reported no errors, warnings, informational messages or hints on the eight saved models. It used the 2.0.0-dev.3.10 library.

## Reproduction

Use a fresh directory copy. With Python 3.10 or newer, run `python3 verify.py --delivered` to check the supplied geometry and file hashes using the standard library. To regenerate, install a compatible Shapely with constrained polygon triangulation. These examples were run with Shapely 2.2.0, GEOS 3.14.1 and NumPy 2.3.5. Run `python3 split_test.py`, `python3 extrusion.py` and `python3 verify.py`. Results for geometry order and projected areas were repeated. Mesh triangulation can depend on the library version. The browser replays the existing data. Regeneration does not edit its copy.

The [schema check](schema-audit.json) records the pinned revision and file hashes. All eight artifacts passed the 33 linked [glTF schemas](https://github.com/KhronosGroup/glTF/tree/748284ce8a88a147e7369ac404963d561a80b44f/specification/2.0/schema). The eight negative controls with a zero accessor count were rejected.
