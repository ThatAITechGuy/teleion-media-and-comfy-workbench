# T40 · Stitching sample heights

Use all four outer profiles of the 513 × 513 quantized surface from T03. For each, compare the full grid with a coarser neighbor sharing every second or fourth sample, in both traversal directions. Keep the source positions, quantization, end points and interpolation rule fixed. The north and south edges run west to east while the other two run north to south. Preserve both corner samples on each edge, so counts across edges are not independent. Include an affine control where full and coarse lines coincide and an asymmetric sawtooth control intended to separate them.

Measure maximum and mean absolute vertical separation at all 513 fine-grid positions, and count nonzero separations. Replace intermediate heights with the height on the coarse segment, first at the exact fractional precision then rounded to decimetres. The exact stitch fails if any vertical separation remains or any anchor moves. Record the maximum displacement from the original samples. Repeat in reverse. Also report whether rounding a previously matching height back into the source file units can reopen a gap.

All values are expressed as integer quarters of a decimetre. The source quantization is 0.1 m. Integer quarter units represent every tested interpolation exactly. No shadow, rasterization, T-junction, collision or normal-map behavior is implied. This is an independent experiment inspired by published terrain approaches, not a benchmark of Godot, Bevy or their add-ons.

## Follow-up after observing large displacements

The first four-way profile comparison moved an input point by up to 132.05 m. As a follow-up, subdivide any coarse interval whose line differs from any original sample by more than 12 m, using the T03 local placement tolerance. Recursively bisect until the rule holds, then evaluate the same rule at a 1 m tolerance. Retain the original coarse anchors. Report the number of extra edge vertices required, in both directions, and reject any claim of improvement if the error bound fails. Do not infer a GPU cost or crack-free image from these one-dimensional tests.
