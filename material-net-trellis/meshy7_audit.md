# Urgent External Deadlines Audit: Meshy-7 (Dec 31, 2026) & World Labs Marble (Jan 8, 2027)

**Audit Timestamp (UTC):** 2026-12-27  
**Machine-Readable Report:** [meshy7_audit.json](file:///Users/taylor/projects/teleion-research/runs/material-net/meshy7_audit.json)  
**Primary Sources:**
- Meshy API Changelog: `https://docs.meshy.ai/en/api/changelog`
- World Labs Marble Discontinuation Notice: `https://docs.worldlabs.ai/discontinuation`

---

## 1. Executive Verdict

| Risk Surface | Deadline | Audit Result | Action Required |
|---|---|---|---|
| **Local codebases (`~/projects/` — all 38 repos + 13 broad roots / 178,687 files)** | **2026-12-31** | **0 breaking `ai_model: "meshy-7"` calls found** | None locally. Vendored ComfyUI `nodes_meshy.py` already remaps `meshy-7` → `meshy-7.1` on line 47. |
| **GitHub `Amarel-Taylor-Scott` (358 repos: 282 public, 76 private)** | **2026-12-31** | **0 matches** in 358-repo metadata, cached trees, public repo filter, and public web search | Run authenticated GitHub Code Search for the 76 private repos (not all cloned locally) once `gh auth login` is active. |
| **GitLab remote repos** | **2026-12-31** | **Unconnected (0 repos audited)** | Run one search in GitLab UI/API for `meshy-7` and `api.meshy.ai`. |
| **World Labs Marble Web / API** | **2027-01-08** (CDN deletion **2027-02-28**) | **0 local Marble API scripts found** | Log into `marble.worldlabs.ai` before Jan 8 to export any saved worlds (see Section 4 checklist). |

---

## 2. Meshy API Retirement Details (Primary Source: `docs.meshy.ai/en/api/changelog`)

### Immediate Cutoff — December 31, 2026 (4 Days Remaining)
- **What breaks:** Requests sending `"ai_model": "meshy-7"` to **Text-to-3D (preview)**, **Image-to-3D**, or **Multi-Image-to-3D** begin returning **HTTP 400**.
- **Required replacement:** Switch geometry requests to `"ai_model": "meshy-7.1"` (same parameters & credit pricing) or `"ai_model": "meshy-7.5"` (current `latest` default; note GLBs are often 2–3× larger and `add_low_poly` + 4K Multi-Image are supported).
- **What is NOT affected:** `meshy-7` remains active as a **texture model** (`texture_model: "meshy-7"`, Retexture `ai_model: "meshy-7"`, and Text-to-3D refine).

### Secondary Meshy Deadlines Surfaced in the Same Changelog
- **January 15, 2027:** Meshy API v1 enters feature freeze.
- **January 28, 2027:** `meshy-6` retires for **both** 3D geometry and textures (HTTP 400). Migrate geometry to `meshy-7.5` and textures to `meshy-7`. (`meshy-6-lite` is unaffected.)
- **March 15, 2027:** Every API v1 endpoint with a v2 equivalent and the local MCP server (`@meshy-ai/meshy-mcp-server`) stop working. Migrate to `/openapi/v2/` and the remote MCP server (`https://mcp.meshy.ai/mcp`).

---

## 3. Detailed Codebase & Remote Audit Evidence

### A. Local Workspace Scans
1. **Prior broad home scan** (`portfolio/private/data/meshy-audit.json`, run `2026-12-27T15:48:14Z` by `portfolio/check_meshy.py`):
   - Covered **13 roots** (`projects`, `Organized/Projects`, `Documents/Codex`, `Neural-Scene-Lab`, `Grokbot-Lab-20261227`, `content-lab`, `file-forge`, `Grokbot-Recovery-20261226`, `agy-direct`, `alsic_research`, `cps-forensics`, `cpsh_screen`, `cpsh_xbrl`).
   - Scanned **178,687** eligible code/config files (`50` skipped) → **0 findings**.
   - *Gap noted:* `check_meshy.py` excluded `~/projects/teleion-research`.
2. **Fresh exhaustive scan of ALL 38 project folders in `~/projects/`** (including `teleion-research` and `baltor`):
   - **37 of 38 sibling project folders:** **0 matches** for `meshy-7`, `meshy_7`, `api.meshy.ai`, `ai_model.*meshy`, `texture_model.*meshy`, `worldlabs.ai`, or `marble.worldlabs`.
   - **`~/projects/teleion-research/` (38 matched files):**
     - **37 files** are research evidence, audit logs, Intel Bit drafts, and discovery records (non-executable references).
     - **1 executable code file:** `runs/ui-kit/runtime/host/comfy_api_nodes/nodes_meshy.py` (29 line hits) — **VERIFIED SAFE FOR DEC 31**:
       - Line 47 (`generation_model_id`): `name = {"meshy-7": "meshy-7.1", "latest": "meshy-latest"}.get(model, model)` proactively remaps legacy UI selection `"meshy-7"` to `"meshy-7.1"`.
       - Lines 106, 238, 339: UI tooltip explicitly states `"meshy-7 runs on meshy-7.1."`.
       - Lines 409 & 541: passes `texture_model="meshy-7"`, which remains valid past Dec 31, 2026.
       - *Jan 28 note:* The node dropdown still lists `"meshy-6"` (lines 105, 237, 338), which will fail with HTTP 400 on **Jan 28, 2027** unless updated upstream in ComfyUI.

### B. Remote GitHub & GitLab Audit (`Amarel-Taylor-Scott`)
- **Portfolio metadata (`portfolio/private/data/github.json` + `github-p000..p336.json`):** `358` repositories (`282` public, `76` private, `0` archived; `351` read + `7` empty/missing). **0** references to `meshy` or `worldlabs`/`marble` in repository names, descriptions, tags, evidence records, or cached repo trees (`tree-*.json`).
- **Public GitHub verification:**
  - `https://github.com/Amarel-Taylor-Scott?tab=repositories&q=meshy` → HTTP 200, **0 repos**.
  - `https://github.com/Amarel-Taylor-Scott?tab=repositories&q=marble` → HTTP 200, **0 repos**.
  - Public web search (`"Amarel-Taylor-Scott" "meshy-7" OR "api.meshy.ai" OR "meshy" site:github.com`) → **0 matches**.
- **Remaining visibility boundary (run manually with credentials):**
  - `gh` CLI is currently not authenticated on this host, so uncloned files inside the **76 private GitHub repos** and any **GitLab** repositories could not be full-text searched.
  - Once authenticated, run:
    ```bash
    gh search code --owner Amarel-Taylor-Scott "meshy-7"
    gh search code --owner Amarel-Taylor-Scott "api.meshy.ai"
    gh search code --owner Amarel-Taylor-Scott "meshy-6"
    ```

---

## 4. World Labs Marble Shutdown Export Checklist (Jan 8, 2027 Cutoff)

**Primary Source:** `https://docs.worldlabs.ai/discontinuation` (verified 2026-12-27)

### Official Wind-Down Timeline
- **Already active:** New Marble account creation disabled.
- **December 8, 2026 (passed):** Plan changes, Marble credit purchases, API credit purchases, and auto-refill ended; paid plans stopped renewing.
- **January 8, 2027 (HARD CUTOFF — 12 DAYS):** Marble web app and Marble API (`api.worldlabs.ai`) are **discontinued**. Worlds can no longer be created, opened, listed, or exported in Marble, and all API calls fail.
- **February 28, 2027 (FINAL DELETION):** Previously saved direct file links on `cdn.marble.worldlabs.ai` remain downloadable until this date; **all account content is permanently deleted afterward**.

### Actionable Export Checklist (Complete Before January 8, 2027)
- [ ] **Web App (`marble.worldlabs.ai`) — Check Account Inventory:** Sign in and list every saved world across any personal or studio accounts.
- [ ] **Download Gaussian Splats:** Open each world → **Download** → save Gaussian splat exports (`.spz` / `.ply`).
- [ ] **Download Collider Meshes:** Open each world → **Download** → save collider / high-quality mesh exports.
- [ ] **Download 360° Panoramas:** For Standard plan or panoramic worlds, select **More options → 360° panorama image** to save equirectangular PNGs.
- [ ] **API Worlds (`api.worldlabs.ai`) — If Any Exist:**
  - [ ] Call **List worlds** (or **Get a world** by ID) using your Marble API key before Jan 8.
  - [ ] Trigger **Export a world** for PLY splats and high-quality meshes before Jan 8.
  - [ ] Save the full direct CDN URLs from `assets` (e.g., `imagery.pano_url`, `splats.spz_urls["500k"]` under `https://cdn.marble.worldlabs.ai/...`) — note that opening `cdn.marble.worldlabs.ai` alone does **not** list files.
  - [ ] Download all binary assets from saved CDN URLs **before February 28, 2027** and verify SHA-256 / non-zero file integrity locally.
- [ ] **Credits & Refunds:** Confirm unused purchased top-up/API credits refund to original payment method after Jan 8, 2027.
- [ ] **Atlas Migration Note:** **Atlas** (`atlas.worldlabs.ai`, docs at `docs.atlas.worldlabs.ai`, keys at `atlas.worldlabs.ai/developers`) is a separate product — **accounts, worlds, API keys, and credits do NOT transfer** from Marble.
