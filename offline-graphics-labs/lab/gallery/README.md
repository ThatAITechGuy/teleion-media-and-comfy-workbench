# Five rooms. One missing exit.

Open index.html locally in a modern browser. There are no accounts, libraries to install or online textures. The view is an original ray-traced gallery with five fixed camera positions. Move between rooms using the visible labels. Drag to turn. The pale button points at the next doorway on the entrance, hall, sculpture and return route. It cannot move the visitor.

## What to try

1. Start in **Missing return**. Enter the hall. Face the sculpture door and enter. Turn around to face the hall. The doorway is there. The link is missing.
2. Switch to **All links** without leaving the room. The return label appears. Go back through the hall to the entrance.
3. Select **Hidden links** and restart. The first room and 360 degree view still work, while the rest of the site is unreachable from the starting point.

## Measurements

| Configuration | Directed links | Destinations from entrance | Destinations with a return | Ordered paths between different rooms |
|---|---:|---:|---:|---:|
| All links | 8 | 5 | 5 | 20 |
| Missing return | 7 | 5 | 4 | 16 |
| Hidden links | 0 | 1 | 1 | 0 |

A room is reachable from itself. The third and fourth columns include the entrance. The last column counts distinct ordered source and destination pairs for which a route exists, excluding self-pairs. Neither a restart nor an editing control counts as a tour link.

The [route table](routes.csv) includes a shortest path in each direction. Run `python3 route_check.py` from a writable copy with Python 3.10+ and assertions enabled to regenerate it. The script checks every subset of the eight directed edges by search and by independent formulas. To reach all five rooms requires four specific outward links. Among the 16 ways to include or remove the four reverse links, only one permits all five returns. These counts describe a tiny synthetic graph. They do not predict the frequency of broken links on any real platform.

## Scene and viewer

The C++17 scene uses five adjacent six-metre rooms, a camera height of 1.56 metres and 819 original geometric primitives. Before each render it tests the eight central sight lines between adjoining camera stations. This checks rays, not wheelchair access or collision clearance. Furniture and art use box, ellipsoid and cylinder primitives, procedurally varied materials, skylight shadows and a local occlusion approximation. The illumination is illustrative. No scans, plan files, third-party imagery, music or photos were used.

The viewer projects five 3072 × 1536 spherical images into an interactive perspective view using WebGL 2 or a CPU fallback. Drag or use the arrow keys to turn. Home faces north. Enter follows a visible label when the panorama is focused. Add #canvas to the viewer address to test CPU projection.

The exported viewer embeds its pictures. For new stills, copy gallery.cpp and render.sh into a clean directory. With clang++ and FFmpeg on macOS, run `sh render.sh` from that copy. The script writes the renderer and five images locally and skips images already present. Open the included viewer.html template with the pack.py script by running `python3 pack.py` once the frames folder is complete. The script writes index.html. The renderer uses a low-priority single process. All code and scene geometry are separate from any client or platform data.

## Design references

The two linked scenes in the [Pannellum example](https://pannellum.org/documentation/examples/tour/) show how destinations can be explicit. The [Kuula plan notes](https://kuula.co/help/downgrade) distinguish stored content from publicly visible navigation features. The gallery is an independent example with invented spaces. It does not connect to either product and makes no performance or conversion claim.

## Evidence and limits

The [browser record](evidence.json) gives the local file hash, byte counts, graphics path, view sizes and input checks. Run `python3 check_source.py` in the example directory to verify the included source digests and compare the recorded transitions against the independent graph calculation. That command checks recorded evidence. It leaves the browser closed and skips large artifacts that are absent. The viewer HTML, compiled executable and rendered JPEGs are generated locally in the source-only GitHub version. The portable demonstration includes its own generated index.html.

The optional browser test in preview.py uses Python Playwright with a locally installed Google Chrome on macOS. Run it after packing in a clean copy. It opens two fresh, offline contexts, disables HTTP caching, blocks service workers and intercepts requests. It writes screenshots into captures/ and replaces evidence.json. Other browsers and graphics drivers can differ. No throughput, frame-rate or universal browser compatibility claim is made. Different compilers or image encoders can change file hashes.

An early scene allowed a window backdrop to cross into a neighboring room. We narrowed the exterior scenery, added a geometric check and regenerated all views. An exhaustive route test also caught an incorrect initial assumption that the hall-to-entrance link always exists. It now treats that edge like every other link.

All geometry, materials, interface and code were authored for this demonstration. There is no third-party media or separate asset license. Check the terms of the repository and retain the exact source revision with any result.

## Recovering a lost graphics context

In an early build, the WebGL loss event was unhandled. The updated viewer prevents the default loss behavior and rebuilds its program and panoramic texture after restoration, preserving the room, route and orientation. The renderer needs no vertex buffer because the vertex shader generates the fullscreen triangle.

The optional browser test now uses the [context-loss extension](https://developer.mozilla.org/en-US/docs/Web/API/WEBGL_lose_context) once in the WebGL view. It compares the raw RGBA bytes, room, orientation, links and visit history with the saved state, then continues through the remaining route. A missing extension or restore after the ten-second limit fails the test. The Canvas 2D fallback has no WebGL objects to restore. The browser simulation does not test operating-system or driver failures.
