# Reverse engineering — community MiCam port for Android 17 (`lisa`)

> Sole baseline for the `micam-lisa` organisation. No stock-firmware dumping
> is used; everything below describes the **community port** that ships MiCam
> on AOSP Android 17 for `lisa`.

## 1. Provenance

| Item | Value |
|---|---|
| Device tree (A17) | `PixelOS-Devices/android_device_xiaomi_lisa`, branch `seventeen` |
| Vendor tree (A17) | `gitlab.com/NoPrincessHere/proprietary_vendor_xiaomi_miuicamera-lisa`, branch `seventeen` (`seventeen-qpr2` also exists) |
| Device.mk hook | `# Inherit MiuiCamera Makefile` → `$(call inherit-product, vendor/xiaomi/miuicamera-lisa/device.mk)` |
| crDroid 13 (A17) `lisa` | Also ships "MIUI Camera" as a working feature (XDA thread, Rocky7842) — same port class |
| App package | `com.android.camera` |
| App version | **5.1.001380.0** (versionCode 510013800), minSdk 29, targetSdk 31, platformBuildVersion 11 |
| App origin | Extracted from `lisa` `OS2.0.8.0.UKOMIXM` (`proprietary-files.txt` header in the vendor tree) |
| APK size / SHA-256 | 108 MiB / `a1a4e89af80cab046a743d24e265dd7fa1fe672358936e55cb9530b96372925f` |
| Integration | `product/priv-app/MiuiCamera/MiuiCamera.apk;OVERRIDES=Aperture` |

A16→A17 delta in the vendor tree is only 4 files (sepolicy target rename to
`platform_app_36`, `ro.miui.ui.version.code/name=V816`): **the same APK blobs
are reused on Android 17**, adapted by the 5 smali patches in §5 plus
priv-app/sepolicy/props. This is why the port works on A17 despite the APK
declaring targetSdk 31.

## 2. Vendor blobs shipped by the community port

From `proprietary-files.txt` (branch `seventeen`):

```
product/priv-app/MiuiCamera/MiuiCamera.apk:system/priv-app/MiuiCamera/MiuiCamera.apk;OVERRIDES=Aperture
system_ext/lib64/libcamera_algoup_jni.xiaomi.so:system/lib64/libcamera_algoup_jni.xiaomi.so
system_ext/lib64/libcamera_mianode_jni.xiaomi.so:system/lib64/libcamera_mianode_jni.xiaomi.so
system_ext/lib64/libmicampostproc_client.so:system/lib64/libmicampostproc_client.so
system_ext/lib64/vendor.xiaomi.hardware.campostproc@1.0.so:system/lib64/vendor.xiaomi.hardware.campostproc@1.0.so;MODULE_SUFFIX=_system
-vendor/etc/camera/st_license.lic
-vendor/etc/camera/st_license.lic:vendor/etc/camera/camera_cnf.txt
```

APK-internal natives (24 `.so`): ArcSoft hand-gesture (`libcamera_arcsoft_handgesture.so`,
`libhandengine.arcsoft.so`), ijkplayer stack, `libmialgo_saliency*`,
`libmiuiblursdk.so`, `libcamera_video_mein_algo_jni.so`,
`libDocumentProcess.so`, `libYuvWatermark.so`, `libbarhopper_v3.so`,
`libmulti-wakeup-engine.so`, `libvideo_extra_*`, `libyuv.so`. Full list in
`inventory/apk-libs.txt`.

Sensor modules behind the HAL (from the `lisa` firmware inventory, for lens
mapping in `device-lisa-config`): wide Samsung GW3-class (`s5kgw3`), ultrawide
Sony IMX355-class (`imx355`), macro (`s5k5e9yx04`), front
(`s5k3t2`); ICP firmware `vendor/firmware/CAMERA_ICP_170.elf`.

## 3. System integration (why a third-party APK cannot just copy this)

- **Priv-app permissions** (`configs/privapp-permissions-miuicamera.xml`):
  `WRITE_MEDIA_STORAGE`, `WRITE_SECURE_SETTINGS`, `INTERACT_ACROSS_USERS`,
  `SYSTEM_CAMERA`, `TURN_SCREEN_ON`, `START_ACTIVITIES_FROM_BACKGROUND`,
  `LOG_COMPAT_CHANGE`/`READ_COMPAT_CHANGE_CONFIG`, MediaTek APU perm.
- **Hidden-API allowlist** sysconfig + `configs/public.libraries-xiaomi.txt`.
- **Properties**: `persist.vendor.camera.privapp.list=com.android.camera`,
  `ro.com.google.lens.oem_camera_package=com.android.camera`,
  `ro.miui.notch=1`, `ro.product.mod_device=_global`,
  `ro.miui.ui.version.code=816` / `.name=V816` (A17).
- **SELinux**: `platform_app_36` may binder-call `hal_camera_default` and
  `vendor_hal_camerapostproc_xiaomi`, open vendor camera data files and
  qdsp/adsprpcd devices — i.e. the ported app talks to a **Xiaomi
  campostproc HAL service** (`vendor.xiaomi.hardware.campostproc@1.0`) that a
  plain third-party app cannot bind.
- **Manifest permissions** additionally include signature-level entries such as
  `INTERACT_ACROSS_USERS_FULL`, `WRITE_SECURE_SETTINGS`, `DEVICE_POWER`,
  `MANAGE_EXTERNAL_STORAGE`, several `com.miui.*`/`com.xiaomi.*` signatures.

Conclusion: direct APK reuse requires a priv-app ROM integration. The
`micam-lisa` reimplementation (`camera-ui`) therefore targets a normal
installable AOSP app and documents every feature that only exists through the
priv-app/HAL-private path (see feature matrix).

## 4. Vendor keys & session operation modes (dex evidence)

59 `com.xiaomi.*` dotted keys and 34 `SESSION_OPERATION_MODE_*` constants were
string-extracted from the three dex files; full inventories live in
`inventory/vendor-keys.txt` and `inventory/session-modes.txt`. Highlights:

- AlgoUp/MiVi2: `com.xiaomi.mfnr.algoup`, `com.xiaomi.mfnr.anchorTimeStamp`,
  `com.xiaomi.mivi2.*`, `com.xiaomi.capturefusion.*`,
  `SESSION_OPERATION_MODE_ALGO_UP*` (NORMAL/MANUAL/SAT/HD/QCFA/BOKEH…).
- ASD/AI: `com.xiaomi.ai.asd.availableSceneMode`,
  `SESSION_OPERATION_MODE_AI_VIDEO_ENHANCED`.
- Stabilization: `com.xiaomi.capabilities.videoStabilization.*` (10 keys) +
  public `CONTROL_VIDEO_STABILIZATION_MODE` — see
  [eis-ois-analysis.md](eis-ois-analysis.md).
- Session-params: `com.xiaomi.sessionparams.*` (fake-sat, bokehRole,
  previewFullSize, EnableVideoHDR…), `com.xiaomi.fakesat.*`,
  `org.codeaurora.qcamera3.*` (QTI HAL keys).

## 5. Android 17 adaptation patches (`miui-camera-patches/`)

| Patch | Purpose |
|---|---|
| 0001 | `ICustomCaptureResult`: add readout-timestamp constructor args (framework change) |
| 0002 | `CameraConstructCompat`: HEIC UltraHDR `StreamConfigurationMap` constructor (A15 QPR2+) |
| 0003 | Shortcut icon drawables |
| 0004 | Disable BackupAgent in manifest |
| 0005 | Revert launcher icon to `ic_launcher_camera` |

These are smali-level framework-compatibility fixes — further evidence the A17
port is "old APK + compat shims + priv-app integration", not a Xiaomi A17 build.

## 6. Method & reproducibility

`scripts/analyze-apk.py` (stdlib only) dumps badging via `aapt2` when present
and string-scans dex + `resources.arsc` for keys/modes/feature strings.
`scripts/fetch-baseline.sh` clones the GitLab `seventeen` vendor tree to a
local scratch dir and prints hashes. Proprietary binaries are never committed.
