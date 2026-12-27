# T12 · Recover the current 3D view

27 December 2026. This test exercises only the local gallery and terrain viewers we wrote during this project. It uses the browser’s documented WebGL loss and restoration extension. The machine’s actual GPU and unrelated pages are left alone. The controller opens a fresh isolated offline browser context with no remote requests or service workers for every case. The desktop viewport is 1280 × 920.

## Plan

Record one baseline for each existing file. Use a repeatable change so the state is distinguishable from startup. Select the sculpture room with the missing return link and turn 15 degrees. In the terrain study choose a 16-pixel threshold, point G and a contour view. Capture the canvas pixels and user-selected controls. Lose the context once per page. Request restoration on the next event turn only if the loss event is handled. On successful restoration wait for repaint and compare the exact WebGL color buffer, scene state and active program, index buffer and texture counts. Count live, linked programs only. The gallery uses a fullscreen triangle generated in the vertex shader, with no index buffer. The terrain has one index buffer and a height and refinement texture. Compare with expected resource counts as well as the before/after view. Check a later input changes the image.

Pass requires a handled loss and restoration, identical saved state, every required object restored, no GL or page errors, zero changed color bytes, and a comparison within 10 seconds of loss for each run. A timeout or unsupported extension is a failed or unavailable case. Repeat three times per viewer after a change. The measured interval includes an event turn and waiting for repaints. It does not model an OS driver failure or performance across devices.

[MDN extension documentation](https://developer.mozilla.org/en-US/docs/Web/API/WEBGL_lose_context) · [Restoration documentation](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextrestored_event) · [Khronos handling notes](https://wikis.khronos.org/webgl/HandlingContextLost)
