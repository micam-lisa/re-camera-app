# EIS / OIS analysis — what the stock (community MiCam A17) app actually sets

Evidence gathered by dex string analysis of `com.android.camera`
5.1.001380.0 (community A17 port baseline). Strings are quoted verbatim;
counts from `scripts/analyze-apk.py` output (see `inventory/`).

## 1. Three layers the stock app uses

### Layer A — public Camera2 keys (portable)

- `CONTROL_VIDEO_STABILIZATION_MODE` — present in `classes2.dex`.
- `LENS_INFO_AVAILABLE_OPTICAL_STABILIZATION` — read from characteristics.
- `LENS_OPTICAL_STABILIZATION_MODE` (+ `*_ON`/`*_OFF` values) — OIS control.
- Log lines: `updateVideoStabilization EIS enable: true`,
  `videoStabilization: EIS isEISPreviewSupported = …`,
  `%updateOIS call setEnableOIS with true`.

### Layer B — vendor capability keys (read-only negotiation)

```
com.xiaomi.capabilities.videoStabilization.quality
com.xiaomi.capabilities.videoStabilization.previewSupported
com.xiaomi.capabilities.videoStabilization.60fpsSupported
com.xiaomi.capabilities.videoStabilization.1080p60fpsSupported
com.xiaomi.capabilities.videoStabilization.dynamicFpsSupported
com.xiaomi.capabilities.videoStabilization.30fpsDynamicSupported
com.xiaomi.capabilities.videoStabilization.60fpsDynamicSupported
com.xiaomi.capabilities.videoStabilization.VHdrSupported
com.xiaomi.capabilities.videoStabilization.endOfStreamType
xiaomi.capabilities.videoStabilization.*   (short forms also present)
```

The app branches on these before enabling anything — i.e. stock behaviour is
itself capability-gated, including per-resolution/fps EIS support.

### Layer C — HAL-private CamX session operation modes (not portable)

```
SESSION_OPERATION_MODE_VIDEO_EIS_8K
SESSION_OPERATION_MODE_VIDEO_SUPEREIS
SESSION_OPERATION_MODE_VIDEO_SUPEREISPRO
SESSION_OPERATION_MODE_VIDEO_BEAUTY_WITH_PREVIEW_EIS
```

Driven by `ComponentRunningSuperEIS` with `EIS_VALUE_OFF / NORMAL / PRO`
(`KEY_SUPER_EIS`, `PARAM_SUPER_EIS`, `SUPER_EIS(_PRO)`, `VALUE_SUPER_EIS_PRO`),
and helpers `configSuperEIS(Pro)`, `isSuperEISEnabled`, `reCheckSuperEIS(Pro)`,
`trackSuperEISChanged`. Notable log lines:

- `Use main camera when SuperEISProValue is normal` — SuperEIS Pro silently
  falls back to the main camera at the "normal" setting.
- `@videoStabilization: disabled EIS and OIS when AutoZoom is opened`
- `YvideoStabilization: disabled EIS and OIS when HDR10+ and HDR are opened at the same time.`
- `ai enhanced video enable EIS` — AI-video-enhanced forces EIS on.

Session op modes are CamX-private: a third-party AOSP app cannot select
`VIDEO_SUPEREISPRO` through the public `SessionConfiguration` API. Reproducing
SuperEIS Pro bit-for-bit would require the priv-app + campostproc HAL path of
the community port itself.

## 2. OIS reality on `lisa`

The app code paths for OIS exist (`setEnableOIS`, `TYPE_OIS`), but capability
discovery (`LENS_INFO_AVAILABLE_OPTICAL_STABILIZATION`) decides at runtime.
The `lisa` sensor inventory (GW3-class wide module, DW9800 actuator files,
no OIS voice-coil evidence in the community firmware inventory) indicates the
main module has **no OIS hardware**. `eis-engine` therefore treats OIS as
probe-and-disable: if the HAL ever advertises it, the UI enables it; otherwise
it is shown as unavailable. No OIS support is fabricated anywhere in
`micam-lisa`.

## 3. What `eis-engine` implements instead

1. **Hardware path (preferred):** probe
   `CONTROL_AVAILABLE_VIDEO_STABILIZATION_MODES`; if `ON` (and
   `PREVIEW_STABILIZATION` on API 31+) is advertised for the active
   resolution/fps, set `CONTROL_VIDEO_STABILIZATION_MODE` via
   Camera2Interop and log the negotiated mode. Per-resolution surprises
   (stock's `60fpsSupported`/`1080p60fpsSupported` caps) are handled by
   re-probing per stream config and falling through to the software path.
2. **Software fallback:** gyroscope + accelerometer fusion (low-pass smoothed
   rotation-vector integration in `eis-engine`), applied as a compensated
   crop/transform on the preview surface during recording, with a timestamped
   CSV gyro/compensation log written next to the recording for offline
   verification. This engages regardless of HAL EIS advertising and is
   labelled in-UI as `SW EIS (fallback)` — never presented as SuperEIS.
3. **Evidence:** `scripts/capture-logcat.sh` in `camera-ui` collects
   `dumpsys media.camera` + `logcat -s EisEngine CameraCore` on-device.

## 4. Verification status

**Verified on device 2026-12-14** (`micam-lisa/docs/verification/lisa-2026-12-14/`):
advertised `availableVideoStabilizationModes=[0 1]` (no PREVIEW=2),
`availableOpticalStabilization=[0]`, session keys
`videoStabilizationMode=[ON]` / `opticalStabilizationMode=[OFF]`, vendor caps
`previewSupported=1`, `1080p60fpsSupported=1`, `60fpsSupported=0`,
`quality=[5,30,6,30,8,30]` — confirming §1–2 on real `lisa` hardware.
Negotiator selected `HARDWARE_ON` during an 18.9 s recording. Stock "sets X"
claims remain dex-evidence from the community A17 MiCam baseline.
