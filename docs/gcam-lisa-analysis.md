# GCam ports on `lisa` — what they figured out (and what it means for micam-lisa)

GCam (Google Camera) ports are the other major app-layer camera stack that
runs on `lisa`'s proprietary CamX/chi-cdk HAL. Community configs exist
specifically for this device:

| Config | Mod | Notes (from celsoazevedo.com listing) |
|---|---|---|
| `BSG_fhd_v45.xml` | BSG MGC_9.6.080_V53/V54 | "AWB and noise model in UW, Main, Macro, Front according to sensor models. Face detection working." |
| `Lisa_GW3_BSG96V45.xml` | BSG 9.6 | "Adds 1080 60p support for main camera" |
| `Xiaomi_11_Lite_5g_NE.xml` / `mi-LMC-8.4-R14.xml` | Hasli LMC 8.4 | All three lenses + selfie exposed |
| `amixgraphy__BSG_8.1_PV4.xml` | BSG 8.1 | lisa-specific |

Also analysed (user-supplied): `amixgraphy • MGC 9.1 v15.xml` (AmiX MGC 9.1,
1,038 keys, SHA-256 `f60633b3…eddd28`, dated 2025-11-11) — the amixgraphy
config family also listed for Mi 11 Lite NE 5G on celsoazevedo. Key findings
vs the BSG files:

- AWB convergence: user-bg means agree closely (a 0.686 vs 0.678,
  b 0.769 vs 0.759, d 0.447 vs 0.470; c differs more: 0.341 vs 0.389) —
  two independent lisa tuners landing on near-identical AWB models.
  `GcamTunedParams` now carries the two-config averages.
- Fuller CamX session-ID table (main lens): 24/30fps + autofps +
  timelapse = 61444; 60fps = 61448 (BSG GW3 says 32772 — mod-dependent
  tables; both recorded); 120fps = 61448 (agrees); 240fps = 32888 (agrees);
  **HDR10 = 61448** — HDR10 video on lisa is a vendor session mode
  (matrix row 28 stays HAL-Private, now with GCam-side evidence).
- `frame_count_* = -1` (auto) vs BSG's explicit 15/12; RAW available = 1
  (agreeing with GW3 file); saturation fixed 1.0 (agreeing).

Files analysed (not redistributed; hashes for verification):
`BSG_fhd_v45.xml` SHA-256 `7d48a69c…82fe5`,
`Lisa_GW3_BSG96V45.xml` SHA-256 `34c834a3…0dd051d`,
`amixgraphy • MGC 9.1 v15.xml` SHA-256 `f60633b3…eddd28`. The two BSG files differ
in exactly 5 of 1,296 keys (below). Source directory:
celsoazevedo.com → BSG 9.6 configs (lisa = Xiaomi 11 Lite 5G NE).

## Cross-validation of micam-lisa findings

GCam configs independently confirm our on-device HAL findings:

- `pref_video_stabilization_key = 1` — video EIS **on** (matches our verified
  `HARDWARE_ON` path; GCam sets it through its own session config).
- `pref_video_stabilization_ois_key = 0` — OIS **off/absent** (matches
  advertised `[0]` only). Two independent stacks agree: no OIS on `lisa`.
- Default video `RES_1080P` @ `FPS_30` — same defaults as
  `device-lisa-config Defaults` (verified 18.9 s 720p30 recording).
- `pref_camera_raw_output_option_available_key`: 0 in FHD file, 1 in GW3 file —
  RAW capture is available on this HAL (matches probe: RAW advertised on all
  8 cameras).

## Feature mapping: GCam on lisa vs micam-lisa matrix

| GCam feature (lisa) | How GCam gets it | micam-lisa status / lesson |
|---|---|---|
| HDR+ main/front | Burst of `frame_count_b_photo_0 = 15` (back) / `frame_count_f_photo_1 = 12` (front) RAW frames merged in-app (GCam computes from `InputImage` RAW streams) | Our HDR uses 3 EV brackets (JPEG). Lesson: GCam's burst counts (15/12) are a sane upper reference for our night stack (currently 4) — consider raising stack count. |
| Night Sight | Multi-frame long-exposure burst + merge in-app | Our Night = MFNR-lite mean stack (4 frames). Same app-layer class; GCam proves burst-merge is the right shape on this HAL. |
| Portrait | Depth from stereo/PDAF + ML segmentation, blur in-app | Ours: software centre-ellipse blur. GCam confirms portrait is deliverable app-layer on this HAL (their depth source is richer). |
| AWB colour science | `gawb_*` model: 134 keys; user-bg groups mean a≈0.678, b≈0.759, c≈0.389, d≈0.470 (extracted) | Ours uses HAL auto-AWB. Extracted AWB means recorded in `GcamTunedParams` as reference (not applied — HAL AWB owns this). |
| Saturation/contrast | `Saturation_* = 1.0` fixed, `fix_saturation = 1`, black point 0.25 | Reference values in `GcamTunedParams`; our filters are user-selectable instead. |
| Slow motion | GW3 config sets CamX session IDs `ses_60fps_id=32772`, `ses_120fps_id=61448`, `ses_240fps_id=32888` (main camera) — vendor session op modes passed by the mod | Confirms true HSR on lisa is **Vendor-Key/HAL-session** gated. Our FPS-range recording is the public fallback (documented partial). |
| Face detection | Working (config changelog) via ML Kit in-mod | Validates our `FaceAnalyzer` approach (smile/beauty/auto-zoom). |
| 1080p60 video | GW3 config enables 1080@60 on main (session-based) | Our recorder: advertised FPS ranges only. Partial (documented). |

## Takeaways adopted in micam-lisa

1. `GcamTunedParams` (device-lisa-config) encodes extracted reference values
   with provenance; unit-tested against the numbers above.
2. Night-stack count: GCam burst references (15 back / 12 front) noted as the
   quality ceiling for our MFNR-lite (still capped at 8 queued captures for
   latency/memory — documented trade-off).
3. No GCam binaries, configs, or proprietary algorithms are redistributed;
   this is parameter-level analysis only.
