# Shorten the same descent

Each of the four flights shares the same endpoints, camera field of view, 10 samples and 12 m vertical agreement check as T03. The tested page uses 240 frames. Here we shorten it to 60, 24 and 12 frames. In the limited setting the receiver accepts at most four tile bodies per frame. Because the root is received first, the client waits until the next frame for the first complete four-child group.

| Frames | Final ready sites at 16 px, limited | Final ready sites at 8 px, limited | Final ready sites at 8 px, unlimited |
|---:|---:|---:|---:|
| 240 | 3 | 7 | 7 |
| 60 | 3 | 7 | 7 |
| 24 | 3 | 4 | 7 |
| 12 | 3 | 3 | 7 |

The claim that reducing the threshold always increases the final count fails. Over 12 frames, both limited settings finished with three ready sites, while the 8-pixel setting provided 19 eligible site-frames and 16 pixels provided seven. A site-frame is one eligible site in one frame. Earlier readiness can be useful even if the final count is identical. The recorded bodies at those settings totaled 89,298 and 54,450 bytes. The quota simulates a deterministic transfer budget, independent of wall time and network conditions.

Run `python3 speed.py /local/path/to/pinned-source.tif` from this directory in a writable copy with Python, NumPy, Pillow and the sibling T03 folder. The program uses a local HTTP server, shuts it down after the test and writes speed.csv and log.json. Three empty-cache runs were identical per configuration. Each of the 240-frame logs matched the prior experiment. The proof concerns an independent client, without a Cesium runtime. [Source data and terms](../T03/README.md).
