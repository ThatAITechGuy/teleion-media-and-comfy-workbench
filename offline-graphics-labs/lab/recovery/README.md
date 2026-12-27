# Restore a lost WebGL view

Two original viewers initially left the simulated context loss unhandled. The update cancels the browser’s default loss behavior, recreates the graphics resources after the restore event and redraws the selected view.

| Local viewer | Prior result | Repeated after fix | GPU objects checked after restore | Changed RGBA bytes |
|---|---|---|---|---:|
| Five-room gallery | Event unhandled | 3 of 3 passed | 1 program, 1 texture, no buffers | 0 of 1,600,500 on each run |
| Rockies | Event unhandled | 3 of 3 passed | 1 program, 2 textures, 1 index buffer | 0 of 3,686,400 on each run |

Chrome 159.0.8154.113, headless, CSS viewport 1280 × 920. Each run used a fresh offline context with service workers blocked. Each case forced exactly one loss with the documented WebGL testing extension inside the controlled page. The elapsed observations included an 80 ms delay and repaints. The six comparisons completed within 161 ms on this run. They are a threshold check for this configuration, not a speed guarantee.

We checked the room history, selected frame and controls in addition to program and texture counts. A later keyboard input had to change the view. No external requests were observed. These tests do not simulate a real device reset, sleep transition or operating-system failure. The prior results and fixed evidence preserve their own hashes. The bundled read-only results are independent from later versions of either viewer.

[Plan and method](protocol.md) · [Prior observations](baseline.json) · [After change](fixed.json) · [WebGL restoration event](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextrestored_event)
