# Who owns a shared face?

An original C++ gallery contains two floor slabs meeting at the north doorway. The slabs overlap by 20 mm. Their top faces occupy the same plane but use different base colors. An exact hit distance cannot decide which color a ray should return.

## What changed

The reference tests the original geometry. The variant adds a wooden threshold across each of the four doorways, covering 104 mm and rising 8 mm. Every camera, sampled ray, scene primitive and ordering rule otherwise stays the same. The control strips lie 180 mm away from the center of each opening.

- The direct search in reversed object order changed the base color for 1,173 of 1,173 north-door samples. All other openings agreed. The hit distance stayed the same in each order.
- The accelerated renderer remained stable over 16 deterministic reshuffles and rebuilds. The result identifies an ambiguity in the scene. It does not demonstrate a flicker in the published viewer.
- With the extra thresholds, all 4,692 seam rays agreed between traversal orders. All 552 neighboring controls retained their original color and distance. The inserted trim changes the surface at the seam by design.

The built viewer and the private films remain the measured original gallery. The trim is an isolated experimental change in seam.cpp. No upstream scenes, assets or tools were executed.

## Reproduce

Use a C++17 compiler. The included gallery.cpp differs from the source used to render the tour only by a compile-time guard around the program entry point and a normal exit code for that function. Run from this directory.

```
clang++ -std=c++17 -O3 -Wall -Wextra -Werror -pedantic seam.cpp -o check-seam
./check-seam > measured.csv
diff -u results.csv measured.csv
```

The checked run used Apple clang 21.0.0 on ARM64. A different C++ library’s tree split order could affect the accelerated comparison. The direct and reverse search isolate what happens without the acceleration structure.

## Source of the question

The [Rattle example](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md) separates a rendering specification from two implementations. Its [scene assumption](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/equation/specs/Ordinary.antt) requires matching surface properties for exposed shared faces. The C++ experiment counts observed differences in base color or material identifier. It does not implement the full Rattle model or constitute a proof. See source-pins.json for the revision, inspected paths, dates and license file identifiers.
