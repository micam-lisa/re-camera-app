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

| # | Feature | Stock implementation mechanism (evidence) | AOSP-portable? | Porting strategy (micam-lisa) |
|---|---|---|---|---|
| 1 | Photo capture | `SESSION_OPERATION_MODE_ALGO_UP_NORMAL` + MiVi2 algoup (`libcamera_algoup_jni.xiaomi.so`, `libcamera_mianode_jni.xiaomi.so`, `vendor.xiaomi.hardware.campostproc@1.0` HAL, `com.xiaomi.mfnr.*` MFNR keys) | Partial | CameraX `ImageCapture` JPEG via `camera-core`. MiVi2/campostproc pipeline stays vendor-only (priv-app); not replicated. |
| 2 | 64MP ultra-pixel | `SESSION_OPERATION_MODE_QCFA`, `NORMAL_ULTRA_PIXEL_PHOTOGRAPHY`, `PROFESSIONAL_ULTRA_PIXEL_PHOTOGRAPHY`, `com.xiaomi.qcfa.supported`, `ic_menu_ultra_pixel_photography_64mp` | Partial | Select the maximum advertised JPEG size from `StreamConfigurationMap` (full-res stream). QCFA remosaic is a CamX session op mode — unavailable publicly. |
| 3 | Portrait (rear) | `SESSION_OPERATION_MODE_ALGO_UP_SINGLE_BOKEH` | Partial | Capture + software background-blur composite (`camera-core` post-process). No depth stream assumed. |
| 4 | Portrait (front) | `SESSION_OPERATION_MODE_FRONT_PORTRAIT` | Partial | Same software blur as rear portrait. |
| 5 | Super Night | `SUPER_NIGHT`, `RAW_SUPER_NIGHT_SE`, `SUPER_NIGHT_YUV2ENGINE` | Partial | Manual long exposure (Camera2Interop) when the HAL advertises manual sensor control; else auto low-light. Multi-frame MFNR fusion is vendor-only. |
| 6 | Pro / manual photo | `SESSION_OPERATION_MODE_MANUAL`, `ALGO_UP_MANUAL(_ULTRA_PIXEL/_G7)` | Yes* | Manual ISO/exposure/focus via Camera2Interop. *Only when `CONTROL_AE_AVAILABLE_MODES`/sensor-info advertise manual control; UI disables otherwise. |
| 7 | Panorama | `SESSION_OPERATION_MODE_PANORMA` | Partial | Guided overlapping captures + naive horizontal stitch (experimental, `camera-core`). Stock CamX pano pipeline not available. |
| 8 | Documents | `libDocumentProcess.so` (edge detect/correct), bundled in APK | Partial | v1: capture + framing guidance only. Perspective correction library is proprietary — not ported (documented limitation). |
| 9 | Long exposure | Bulb/long `SENSOR_EXPOSURE_TIME` capture mode | Yes* | Long-exposure manual capture when advertised; capped by `SENSOR_INFO_EXPOSURE_TIME_RANGE`. |
| 10 | Macro (telemacro) | Lens switch to 5MP macro module (`s5k5e9yx04`), `macro_mode_use_hint` | Yes* | Switch logical/physical camera by focal-length probe (`device-lisa-config`). *Depends on HAL exposing the macro camera to apps. |
| 11 | HDR photo | AlgoUp HDR (`ALGO_UP_*` + HDR scene handling) | Partial | `CONTROL_SCENE_MODE_HDR` / auto-HDR when advertised; otherwise single-frame JPEG. |
| 12 | AI scene detection | `com.xiaomi.ai.asd.availableSceneMode`, `com.xiaomi.ai.misd.MiAlgoAsdVersion` | No | Vendor ASD service. Not ported; auto AE/AF only. |
| 13 | Filters / colour styles | App-side render engine (`com.xiaomi.renderengine`), LUT assets | Partial | Not in v1 (documented). Capture is unfiltered JPEG. |
| 14 | Watermark / AI watermark | `libYuvWatermark.so` app-side burn-in, watermark assets under `assets/watermarks/` | Yes | Canvas-drawn timestamp/device watermark burned into saved JPEG (`camera-core`). |
| 15 | Voice shutter | App-side speech trigger ("Voice shutter" UI string) | Yes | `SpeechRecognizer` keyword ("cheese"/"capture") where a recognizer exists. |
| 16 | Timed burst | App-side multi-capture ("Timed burst" UI strings) | Yes | N-frame burst via repeated `ImageCapture`; count configurable. |
| 17 | Hand-gesture shutter | ArcSoft `libcamera_arcsoft_handgesture.so` + `libhandengine.arcsoft.so` | No | Proprietary gesture library. Not ported. |
| 18 | Barcode / QR scanner | ML Kit barcode models + `libbarhopper_v3.so` bundled | Partial | Out of v1 camera-core scope (documented); preview-only scanner is a future module. |
| 19 | Video recording | `SESSION_OPERATION_MODE_VIDEO` | Yes | CameraX `Recorder` (MediaMuxer/mp4) via `camera-core`. |
| 20 | Video EIS (standard) | `CONTROL_VIDEO_STABILIZATION_MODE` (public Camera2 key present in dex) | Yes** | `eis-engine` sets ON when `CONTROL_AVAILABLE_VIDEO_STABILIZATION_MODES` advertises it. **Runtime-probed on `lisa`; never assumed. |
| 21 | SuperEIS / SuperEIS Pro | `SESSION_OPERATION_MODE_VIDEO_SUPEREIS(_PRO)`, `ComponentRunningSuperEIS`, `EIS_VALUE_OFF/NORMAL/PRO`, caps `com.xiaomi.capabilities.videoStabilization.*` | No | HAL-private CamX session op mode + in-HAL gyro algo. Fallback: standard HW EIS (row 20), else `eis-engine` software gyro compensation with CSV log. See [eis-ois-analysis.md](eis-ois-analysis.md). |
| 22 | Preview EIS | `SESSION_OPERATION_MODE_VIDEO_BEAUTY_WITH_PREVIEW_EIS`, `isEISPreviewSupported`, cap `...videoStabilization.previewSupported` | Partial | `PREVIEW_STABILIZATION` mode (API 31+) when advertised; else software preview transform in `eis-engine`. |
| 23 | OIS | `LENS_INFO_AVAILABLE_OPTICAL_STABILIZATION`, `LENS_OPTICAL_STABILIZATION_MODE_*`, `setEnableOIS` | HW absent† | Probed at runtime and disabled gracefully. †`lisa` main module (GW3-class) has no OIS actuator in the community sensor inventory; capability is verified on-device, never fabricated. |
| 24 | Slow motion | `HIGH_SPEED`, `CONSTRAINED_HIGH_SPEED`, `HFR_120`, `HSR_60` | Partial | CameraX high-speed/session config when advertised (`StreamConfigurationMap` HSR); else clear "not advertised on this HAL" message + 60fps fallback. |
| 25 | Time-lapse | App-side interval capture | Yes | Interval `ImageCapture` series in `camera-core`; frames saved to MediaStore (mux is best-effort). |
| 26 | Night video | `com.xiaomi.night_video`, `SESSION_OPERATION_MODE_VIDEO_SUPER_NIGHT` | Partial | Best-effort low-light video (fps/exposure caps via interop where advertised). Vendor night-video pipeline not available. |
| 27 | Pro video | `com.xiaomi.pro_video` | Partial | Manual video parameters where advertised; otherwise standard recorder. |
| 28 | HDR10 video | `SESSION_OPERATION_MODE_HDR10`, `com.xiaomi.hdr10` | No | Vendor op mode. Standard HDR video only if the HAL advertises it. |
| 29 | AI video enhanced | `SESSION_OPERATION_MODE_AI_VIDEO_ENHANCED` (forces EIS on) | No | Vendor pipeline. Not ported. |
| 30 | Auto-zoom (tracking) | `SESSION_OPERATION_MODE_AUTO_ZOOM`; stock disables EIS+OIS while active | No | Not ported; manual zoom slider instead. EIS interaction documented in eis-engine. |
| 31 | Dual video | `SESSION_OPERATION_MODE_DUAL_VIDEO`, `com.xiaomi.duo_video` | No (v1) | Concurrent multi-camera is not reliably exposed via CameraX. Documented limitation. |
| 32 | Dolly zoom | `SESSION_OPERATION_MODE_DOLLY_ZOOM`, `com.xiaomi.mode_dollyzoom` | Partial (concept) | Not ported in v1; recorded as future work (synchronised zoom/FOV ramp). |
| 33 | Clone mode | `SESSION_OPERATION_MODE_CLONE_MODE`, `com.xiaomi.mode_clone_*` | No | Vendor effect pipeline. Not ported. |
| 34 | Vlog / short video / Mi Live | `SESSION_OPERATION_MODE_VV`/`MI_LIVE`, ijkplayer filter stack | No | Editor/filter product surface. Not ported. |
| 35 | Mimoji (AR avatar) | `SESSION_OPERATION_MODE_MIMOJI`, `com.xiaomi.mimoji_module` | No | AR avatar stack. Not ported. |
| 36 | Ambilight | `SESSION_OPERATION_MODE_AMBILIGHT`, per-device `ambilight_parameter.xml` | No | Vendor effect. Not ported. |
| 37 | Lens switch / torch / zoom / front cam | Standard Camera2 concepts; aux via `vendor.camera.aux.packagelist` | Yes | `camera-core` + `device-lisa-config` lens map; torch/zoom exposed in UI. |
| 38 | Ultra HDR HEIC | Community patch 0002 adds HEIC_ULTRAHDR `StreamConfigurationMap` construction for A15/A17 frameworks | Partial | JPEG default; HEIC only if advertised. Stock HEIC UltraHDR path is framework-internal. |
| 39 | Beauty mode | `SESSION_OPERATION_MODE_VIDEO_BEAUTY*`, `libmiuiblursdk.so` | No | Proprietary beauty SDK. Not ported. |
| 40 | Face-unlock session | `SESSION_OPERATION_MODE_FACE_UNLOCK` | N/A | System/biometric surface, not a camera-app feature. Ignored. |

### Reading the matrix honestly

Rows marked **No** are not silently dropped: each names the private mechanism
and, where one exists, the closest public equivalent shipped instead. Rows
marked **Partial/Yes\*** are gated on runtime `CameraCharacteristics` probing
in `camera-core`/`eis-engine` — on a given `lisa` HAL build the feature may
report "not advertised" in-app and in logcat rather than failing silently.
