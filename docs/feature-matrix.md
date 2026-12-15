# Feature matrix — community MiCam (Android 17) on `lisa`

Baseline: community MiCam port for Android 17 (PixelOS `seventeen` +
`proprietary_vendor_xiaomi_miuicamera-lisa` `seventeen`), `com.android.camera`
5.1.001380.0 from `lisa` OS2.0.8.0.UKOMIXM. See
[reverse-engineering.md](reverse-engineering.md) for evidence and hashes.

Portability key: **Yes** = implementable with public Camera2/CameraX on AOSP.
**Partial** = closest AOSP equivalent differs from stock (documented).
**No** = depends on a HAL-private path, proprietary algo library, or MIUI
framework service unavailable to third-party apps; closest equivalent (if any)
is stated. Nothing below is claimed beyond what the HAL advertises at runtime —
`camera-ui`/`eis-engine` probe `CameraCharacteristics` on-device and degrade
gracefully.

| # | Feature | Stock implementation mechanism (evidence) | AOSP-portable? | Porting strategy (micam-lisa) | HAL Dependency Class |
|---|---|---|---|---|---|
| 1 | Photo capture | `SESSION_OPERATION_MODE_ALGO_UP_NORMAL` + MiVi2 algoup (`libcamera_algoup_jni.xiaomi.so`, `libcamera_mianode_jni.xiaomi.so`, `vendor.xiaomi.hardware.campostproc@1.0` HAL, `com.xiaomi.mfnr.*` MFNR keys) | Partial | CameraX `ImageCapture` JPEG via `camera-core`. MiVi2/campostproc pipeline stays vendor-only (priv-app); not replicated. **Verified on device 2026-12-14** (JPEG stills in DCIM/MiCamLisa; docs verification bundle). | **HAL-Private** |
| 2 | 64MP ultra-pixel | `SESSION_OPERATION_MODE_QCFA`, `NORMAL_ULTRA_PIXEL_PHOTOGRAPHY`, `PROFESSIONAL_ULTRA_PIXEL_PHOTOGRAPHY`, `com.xiaomi.qcfa.supported`, `ic_menu_ultra_pixel_photography_64mp` | Partial | Select the maximum advertised JPEG size from `StreamConfigurationMap` (full-res stream). QCFA remosaic is a CamX session op mode — unavailable publicly. **Verified on device**: max advertised JPEG stream 3472×3472 on `lisa`; no 64 MP public stream. | **HAL-Private** |
| 3 | Portrait (rear) | `SESSION_OPERATION_MODE_ALGO_UP_SINGLE_BOKEH` | Partial | Capture + software background-blur composite (`camera-core` post-process). No depth stream assumed. | **HAL-Private** |
| 4 | Portrait (front) | `SESSION_OPERATION_MODE_FRONT_PORTRAIT` | Partial | Same software blur as rear portrait. | **HAL-Private** |
| 5 | Super Night | `SUPER_NIGHT`, `RAW_SUPER_NIGHT_SE`, `SUPER_NIGHT_YUV2ENGINE` | Partial | Manual long exposure (Camera2Interop) when the HAL advertises manual sensor control; else auto low-light. App-layer MFNR-lite implemented 2026-12-15: `takeNightStack` mean stack (static scene) — fusion quality differs from in-HAL MFNR. | **HAL-Private** |
| 6 | Pro / manual photo | `SESSION_OPERATION_MODE_MANUAL`, `ALGO_UP_MANUAL(_ULTRA_PIXEL/_G7)` | Yes* | Manual ISO/exposure/focus via Camera2Interop. *Only when advertised. **Verified on device**: manual sensor + RAW advertised on all 8 cameras; PRO mode binds with manual interop. | **Public-API** |
| 7 | Panorama | `SESSION_OPERATION_MODE_PANORMA` | Partial | Guided overlapping captures + naive horizontal stitch (experimental, `camera-core`). Stock CamX pano pipeline not available. | **HAL-Private** |
| 8 | Documents | `libDocumentProcess.so` (edge detect/correct), bundled in APK | Partial | v1: capture + framing guidance only. Perspective warp implemented 2026-12-15 at app layer (`DocumentPerspective` quad+Coons warp, Doc=Binary); clean-room, not Xiaomi's lib. | **App-Layer** Stock lib is APK-bundled (app-layer native), proprietary — not ported. |
| 9 | Long exposure | Bulb/long `SENSOR_EXPOSURE_TIME` capture mode | Yes* | Long-exposure manual capture when advertised; capped by `SENSOR_INFO_EXPOSURE_TIME_RANGE`. | **Public-API** |
| 10 | Macro (telemacro) | Lens switch to 5MP macro module (`s5k5e9yx04`), `macro_mode_use_hint` | Yes* | Switch logical/physical camera by focal-length probe (`device-lisa-config`). **Verified on device**: id=2 (4.1 mm, minFocus 33.3) classified MACRO; stills captured via macro selection. | **Public-API** |
| 11 | HDR photo | AlgoUp HDR (`ALGO_UP_*` + HDR scene handling) | Partial | `CONTROL_SCENE_MODE_HDR` / auto-HDR when advertised; otherwise single-frame JPEG. | **HAL-Private** |
| 12 | AI scene detection | `com.xiaomi.ai.asd.availableSceneMode`, `com.xiaomi.ai.misd.MiAlgoAsdVersion` | No | Vendor ASD service. Not ported; auto AE/AF only. | **HAL-Private** Vendor-key gated (`ai.asd`) but ASD execution is a vendor service — ambiguous, defaults HAL-Private. |
| 13 | Filters / colour styles | App-side render engine (`com.xiaomi.renderengine`), LUT assets | Partial | Not in v1 (documented). Capture is unfiltered JPEG. | **App-Layer** |
| 14 | Watermark / AI watermark | `libYuvWatermark.so` app-side burn-in, watermark assets under `assets/watermarks/` | Yes | Canvas-drawn timestamp/device watermark burned into saved JPEG (`camera-core`). | **App-Layer** |
| 15 | Voice shutter | App-side speech trigger ("Voice shutter" UI string) | Yes | `SpeechRecognizer` keyword ("cheese"/"capture") where a recognizer exists. | **App-Layer** |
| 16 | Timed burst | App-side multi-capture ("Timed burst" UI strings) | Yes | N-frame burst via repeated `ImageCapture`; count configurable. | **App-Layer** |
| 17 | Hand-gesture shutter | ArcSoft `libcamera_arcsoft_handgesture.so` + `libhandengine.arcsoft.so` | No | Proprietary gesture library. Not ported. | **App-Layer** ArcSoft lib is APK-bundled (app-layer native), proprietary — not ported. |
| 18 | Barcode / QR scanner | ML Kit barcode models + `libbarhopper_v3.so` bundled | Partial | Out of v1 camera-core scope (documented); preview-only scanner is a future module. | **App-Layer** |
| 19 | Video recording | `SESSION_OPERATION_MODE_VIDEO` | Yes | CameraX `Recorder` (MediaMuxer/mp4) via `camera-core`. **Verified on device**: 18.92 s H.264 1280×720 @ ~29.9 fps. | **Public-API** |
| 20 | Video EIS (standard) | `CONTROL_VIDEO_STABILIZATION_MODE` (public Camera2 key present in dex) | Yes** | `eis-engine` sets ON when advertised. **Verified on device 2026-12-14**: advertised `[0 1]`, session `videoStabilizationMode=[ON]`, negotiator `HARDWARE_ON`. | **Public-API** |
| 21 | SuperEIS / SuperEIS Pro | `SESSION_OPERATION_MODE_VIDEO_SUPEREIS(_PRO)`, `ComponentRunningSuperEIS`, `EIS_VALUE_OFF/NORMAL/PRO`, caps `com.xiaomi.capabilities.videoStabilization.*` | No | HAL-private CamX session op mode + in-HAL gyro algo. Fallback (**Steady PRO / OIS-emu remake**): `eis-engine` SW-fast gyro crop (alpha 0.18) incl. recorded-stream SCALER_CROP_REGION + CSV log — verified on device 2026-12-15 (`cmd sw level=swfast`, SOFTWARE_FALLBACK decision during recording). See [eis-ois-analysis.md](eis-ois-analysis.md). | **HAL-Private** |
| 22 | Preview EIS | `SESSION_OPERATION_MODE_VIDEO_BEAUTY_WITH_PREVIEW_EIS`, `isEISPreviewSupported`, cap `...videoStabilization.previewSupported` | Partial | `PREVIEW_STABILIZATION` when advertised; else software transform. **Verified**: public modes `[0 1]` (no PREVIEW=2) despite vendor `previewSupported=1`; HW ON path taken, preview renders stabilized-session frames. | **Vendor-Key** Negotiated via vendor caps (`…videoStabilization.previewSupported=1` on device) with public ON execution verified. |
| 23 | OIS | `LENS_INFO_AVAILABLE_OPTICAL_STABILIZATION`, `LENS_OPTICAL_STABILIZATION_MODE_*`, `setEnableOIS` | HW absent† | Probed at runtime and disabled gracefully. **Verified on device**: advertised `[0]` only, session `opticalStabilizationMode=[OFF]`. Software OIS-emulation = SW-fast crop (row 21 remake). | **Public-API** |
| 24 | Slow motion | `HIGH_SPEED`, `CONSTRAINED_HIGH_SPEED`, `HFR_120`, `HSR_60` | Partial | Public FPS-range path measured ~29.8 fps on device (ffprobe); vendor session-API path (opMode 61448 via com.xiaomi.sessionparams.operation) is **rejected at configure** and per-request key is **ignored** (both verified 2026-12-15) — true HSR remains HAL-private. HSR configs present on ids 0/1/7 (absent 2/3). | **Public-API** |
| 25 | Time-lapse | App-side interval capture | Yes | Interval `ImageCapture` series in `camera-core`; frames saved to MediaStore (mux is best-effort). | **App-Layer** |
| 26 | Night video | `com.xiaomi.night_video`, `SESSION_OPERATION_MODE_VIDEO_SUPER_NIGHT` | Partial | Best-effort low-light video (fps/exposure caps via interop where advertised). Vendor night-video pipeline not available. | **HAL-Private** |
| 27 | Pro video | `com.xiaomi.pro_video` | Partial | Manual video parameters where advertised; otherwise standard recorder. | **HAL-Private** Vendor session (`pro_video`); public manual-param fallback only — ambiguous, defaults HAL-Private. |
| 28 | HDR10 video | `SESSION_OPERATION_MODE_HDR10`, `com.xiaomi.hdr10` | No | Vendor op mode (GCam amixgraphy config sets a CamX HDR10 session ID on lisa — independent evidence). Standard HDR video only if the HAL advertises it. | **HAL-Private** |
| 29 | AI video enhanced | `SESSION_OPERATION_MODE_AI_VIDEO_ENHANCED` (forces EIS on) | No | Vendor pipeline. Not ported. | **HAL-Private** |
| 30 | Auto-zoom (tracking) | `SESSION_OPERATION_MODE_AUTO_ZOOM`; stock disables EIS+OIS while active | No | Face-tracking zoom implemented 2026-12-15 at app layer (ML Kit face size -> zoom ratio, AutoZoom toggle); manual slider remains. Stock behaviour disables EIS+OIS while active — ours keeps EIS negotiated (documented difference). | **HAL-Private** |
| 31 | Dual video | `SESSION_OPERATION_MODE_DUAL_VIDEO`, `com.xiaomi.duo_video` | No (v1) | Concurrent multi-camera is not reliably exposed via CameraX. Documented limitation. | **HAL-Private** |
| 32 | Dolly zoom | `SESSION_OPERATION_MODE_DOLLY_ZOOM`, `com.xiaomi.mode_dollyzoom` | Partial (concept) | Implemented 2026-12-15: synchronised zoom ramp during recording (`startRecordingDolly`, Dolly toggle). Device record pass 2026-12-15 (adb `dolly` toggle, VIDEO landed). | **HAL-Private** |
| 33 | Clone mode | `SESSION_OPERATION_MODE_CLONE_MODE`, `com.xiaomi.mode_clone_*` | No | Implemented 2026-12-15: two-shot diff clone composite (`CloneComposite`, Clone mode, static camera). | **HAL-Private** |
| 34 | Vlog / short video / Mi Live | `SESSION_OPERATION_MODE_VV`/`MI_LIVE`, ijkplayer filter stack | No | Editor/filter product surface. Not ported. | **App-Layer** |
| 35 | Mimoji (AR avatar) | `SESSION_OPERATION_MODE_MIMOJI`, `com.xiaomi.mimoji_module` | No | AR avatar stack. Not ported. | **HAL-Private** `SESSION_OPERATION_MODE_MIMOJI` implicates a HAL session — ambiguous, defaults HAL-Private. |
| 36 | Ambilight | `SESSION_OPERATION_MODE_AMBILIGHT`, per-device `ambilight_parameter.xml` | No | Vendor effect. Not ported. | **HAL-Private** |
| 37 | Lens switch / torch / zoom / front cam | Standard Camera2 concepts; aux via `vendor.camera.aux.packagelist` | Yes | `camera-core` + `device-lisa-config` lens map; torch/zoom exposed in UI. | **Public-API** |
| 38 | Ultra HDR HEIC | Community patch 0002 adds HEIC_ULTRAHDR `StreamConfigurationMap` construction for A15/A17 frameworks | Partial | JPEG default; HEIC only if advertised. Stock HEIC UltraHDR path is framework-internal. | **HAL-Private** Framework-internal config construction — ambiguous for 3rd-party apps, defaults HAL-Private. |
| 39 | Beauty mode | `SESSION_OPERATION_MODE_VIDEO_BEAUTY*`, `libmiuiblursdk.so` | No | App-layer smoothing implemented 2026-12-15: ML Kit face rect + feathered blur blend (`FaceEffects.smoothRegion`, Beauty toggle). | **App-Layer** Beauty SDK is APK-bundled (app-layer native), proprietary — not ported. |
| 40 | Face-unlock session | `SESSION_OPERATION_MODE_FACE_UNLOCK` | N/A | System/biometric surface, not a camera-app feature. Ignored. | **HAL-Private** |

| 41 | Super Moon (SuperMoonModule) | High digital zoom (HAL zoomRatioRange max 10.0 on lisa) + EIS tracking; stock uses CamX zoom + moon enhancement | Partial | Implemented 2026-12-15: SUPERMOON mode presets zoom to HAL max (10x) at bind; HAL maxDigitalZoom=10 caps below stock 30x marketing zoom (vendor tensor zoom unavailable). | **Public-API** |
| 42 | Film Dream (FilmDreamModule) | Cinematic soft-glow filter presets (app-side render) | Yes | Implemented 2026-12-15: GLOW filter (blur screen-blend, 35% mix) in ColorFilters/PostProcess. | **App-Layer** |
| 43 | Time Freeze (TimeFreezeModule) | Burst capture with frozen-moment selection | Partial | Implemented 2026-12-15: clip record + freeze-frame extract on second shutter (`toggleFreeze`); device pass same day (FREEZE clip + `_freeze.jpg` landed). Stock editor UI (scrub/adjust) remains documented delta. | **App-Layer** |
| 44 | Faker (FakerModule) | Purpose not established from available artefacts (decompiled sources are local-only and were cleaned; class inventory only) | Unknown | Not ported. Recorded honestly as unknown rather than guessed. | **HAL-Private** (ambiguous defaults private) |

### HAL Dependency Class (added 2026-12-14)

- **Public-API** — achievable via public Camera2/CameraX keys (verified on device where marked).
- **Vendor-Key** — availability negotiated via vendor capability keys readable in
  `CameraCharacteristics`; execution through a public path or the closest public fallback.
- **HAL-Private** — stock execution requires CamX-private session modes, the MiVi2/campostproc
  pipeline, or vendor services. Never reclassified portable without on-device evidence.
  Ambiguous rows default to HAL-Private (noted inline).
- **App-Layer** — stock implements it inside the APK (bundled native lib / app logic);
  portable in principle at the app layer (proprietary-lib rows marked accordingly).

### Reading the matrix honestly

Rows marked **No** are not silently dropped: each names the private mechanism
and, where one exists, the closest public equivalent shipped instead. Rows
marked **Partial/Yes\*** are gated on runtime `CameraCharacteristics` probing
in `camera-core`/`eis-engine` — on a given `lisa` HAL build the feature may
report "not advertised" in-app and in logcat rather than failing silently.
