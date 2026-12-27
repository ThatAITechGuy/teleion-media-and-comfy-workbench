# How much city can you see before loading the buildings?

Apple USD Tools 0.25.11 · 27 December 2026 · Synthetic scenes in metres

Keep district placements and useful bounds above the payload if an unloaded inspector needs to find them. Verify those bounds when geometry changes. This small test exercises scene composition and listings on one machine. It leaves viewport and stage-only load performance open.

## A counterexample

We lowered the declared height of District_07 from 22 to 10 metres while keeping the same buildings. All three scenes passed the default command-line usdchecker on this build. An independent comparison against the flattened, axis-aligned cubes found 79 of that district’s 144 roofs above the stale hint. A schema check succeeded even when the preview metadata was wrong. The scope here is the one specific change and checker invocation.

## Reproduce

Use a disposable directory on macOS with Python 3.10 or newer and the named Apple USD Tools on /usr/bin. These commands generate the fixture and overwrite only the study outputs in that working directory. Save copies first if you want to retain the shipped comparison.

```
python3 build.py
python3 measure.py
python3 geometry.py
```

Inspect the output of /usr/bin/usdtree --flatten --attributes --unloaded fixture/visible.usda and compare with fixture/buried.usda. Remove --unloaded to include all 2,880 buildings. The top layer has 20 Xforms in either case. Both versions show the 20 hints when fully loaded. Only visible.usda shows them when payloads are unloaded. The loader still sees all 20 translations in each unloaded scene. Certificates of general USD correctness are outside the scope of this fixture. The geometry check handles only our fixed translation and scale conventions.

## Measurements

Two runs each excluded a warm-up pair and alternated execution order for 12 measured pairs. Full versus unloaded median whole-command times were 38.067 versus 18.745 ms and 40.429 versus 20.762 ms. The full tree contained 475,141 bytes. The unloaded tree contained 2,821 bytes. The command includes launch, layer composition, listing, transfer of text and timing overhead. A smaller listing alone could explain a portion of the difference. The output cannot establish the speedup for an editor, renderer, gameplay or stage opening by itself. Peak memory and maximum resident set size are recorded separately in bytes as reported by the system time utility. Timings depend on hardware, load and cache state.

The CSVs contain the two timing samples and the independent comparison by district. The browser page is a schematic view reconstructed from flattened geometry and actual command results. It does not run a USD client. Rebuilding the fixtures does not change the saved HTML.

## Documentation

- [OpenUSD stage loading](https://openusd.org/25.11/api/class_usd_stage.html) covers the payload load policy.
- [Bounding box cache](https://openusd.org/25.11/api/class_usd_geom_b_box_cache.html) explains the opt-in useExtentsHint flag, model roots and unloaded prims. Seeing the attribute in the listing alone does not mean every viewer uses it.
- [OpenUSD performance guidance](https://openusd.org/release/maxperf.html) covers payload placement.
