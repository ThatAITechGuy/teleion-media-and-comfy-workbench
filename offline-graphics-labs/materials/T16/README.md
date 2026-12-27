# A normal map across a mirrored seam

Two independent quads represent a plane. Each has its own four vertices and two triangles. On one quad, increasing U follows +X. On the other it follows −X in the mirrored version. Both have +Z surface normals and increasing V along +Y. The texture is a deterministic, uncompressed RGB PNG generated from a small trigonometric relief. It contains no third-party imagery.

## Observations

The authored tangent frame and one derived from the UV and position differences agreed within rounding at all 100 sampled pairs per layout. Losing the fourth component of the tangent on the mirrored layout moved **98 of 100** pairs beyond two degrees. The maximum change was 47.768199 degrees. Across 24 lights, the largest change in clamped diffuse intensity was 0.66332942 on a scale from zero to one. Dropping the sign produced zero such failures on the nonmirrored control. That control alone would have missed the fault.

A tangent supplies both its direction and the sign needed to build the second in-plane basis direction. The [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#meshes) uses the cross product of the surface normal and tangent, multiplied by the tangent’s fourth component. See also the [MikkTSpace callback documentation](https://github.com/mmikk/MikkTSpace/blob/master/mikktspace.h) on preserving the sign with unindexed results.

## Try the files

Open mirrored-authored.gltf and mirrored-derive.gltf under the same lighting in the intended importer. The first contains four-component tangents. The second omits them. Compare against the two control files. The normal maps, positions and indices are fixed within each pair and embedded in each file. Normal.png is the same data for inspection. The display page intentionally includes a sign-discarding comparison as a negative control. The error table is measured on the geometry and normal samples, separate from the presentation colors.

Run `python3 tangent.py` from a writable copy using NumPy and Pillow. The script writes four original files, their shared normal texture, a per-side comparison table and a manifest. It reads its own exported buffers and the PNG back before testing. Compare the two returned frames in a production importer before drawing broader conclusions. The tested UV charts are orthogonal, flat and nondegenerate. This exercise does not validate a production importer or implement the general MikkTSpace algorithm. The glTF files were checked structurally against the intended fixture. A separate official glTF validator was not run.

## Additional schema check

After the first numerical run, all four exported glTF files passed validation against the 33 linked JSON schemas from [Khronos revision 748284ce8a88a147e7369ac404963d561a80b44f](https://github.com/KhronosGroup/glTF/tree/748284ce8a88a147e7369ac404963d561a80b44f/specification/2.0/schema). For each input, a deliberately invalid zero accessor count was rejected. The accompanying schema-audit.json records the input hashes and schema blob IDs. To repeat this structural check, use Python with jsonschema and referencing and point `python3 structure.py /path/to/schema` at the pinned schema directory. The structural test and the fixture-specific numerical comparisons are separate. The full Khronos glTF Validator application has not been run.
