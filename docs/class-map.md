# Class map — original MiCam (com.android.camera 5.1.001380.0) via jadx

Decompiled locally with jadx 1.5.7 (8,796 Java files incl. bundled libs).
Decompiled source is proprietary and **never committed**; this map and
`inventory/class-map.txt` (2,539 `com.android.camera`/`com.xiaomi` class
names; regenerated 2026-12-15 by micam-lisa/tools Actions pipeline) are factual inventories only. Regenerate locally:
`scripts/fetch-baseline.sh && scripts/decompile.sh` (output gitignored).

## Largest packages (com.android.camera / com.xiaomi)

- `com.android.camera.protocol.protocols` — 91
- `com.android.camera.ui` — 71
- `com.android.camera` — 70
- `com.xiaomi.onetrack.api` — 46
- `com.android.camera.effect.renders` — 38
- `com.android.camera2.compat.theme.common` — 36
- `com.android.camera.fragment.beauty` — 32
- `com.android.camera.data.data.config` — 29
- `com.android.camera.resource` — 28
- `com.android.camera2` — 28
- `com.xiaomi.onetrack.util` — 28
- `com.android.camera.constant` — 27
- `com.android.camera.data.data.runing` — 24
- `com.android.camera.fragment` — 20
- `com.android.camera.module` — 19

## Feature-relevant classes (231; full list in `inventory/feature-classes.txt`)

- `com.android.camera.data.data.runing.ComponentRunningSuperEIS`
- `com.android.camera.data.data.runing.ComponentRunningEisPro`
- `com.android.camera.data.data.runing.ComponentRunningDocument`
- `com.android.camera.data.data.config.ComponentRunningMacroMode`
- `com.android.camera.constant.AiSceneModeConstant`
- `com.android.camera.constant.ModeConstant`
- `com.android.camera.aiwatermark.parser.AIWatermarkParser`

## Native binaries

24 APK-bundled arm64 libs + 4 system_ext libs (algoup/mianode/campostproc).
Exports inventoried in `inventory/native-exports.txt` + full per-lib inventories (nm/readelf/strings/objdump) under `inventory/native-apk/` and `inventory/native-system/` (tools Actions artifacts); clean-room port
status per library lives in `micam-lisa/native-ports` (`NativeLibSpecs`).
HAL-private libs (algoup, mianode, campostproc, video extras, saliency,
MiEin) are documented BLOCKED there — never reclassified without evidence.
