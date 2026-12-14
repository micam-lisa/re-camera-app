# re-camera-app

Reverse-engineering artefacts for the **community MiCam port for Android 17**
on Xiaomi 11 Lite 5G NE (`lisa`, SM7325 / Snapdragon 778G).

This is the sole reverse-engineering baseline for the whole `micam-lisa`
organisation:

- Upstream community port: PixelOS `seventeen` device tree
  (`PixelOS-Devices/android_device_xiaomi_lisa`, branch `seventeen`) inheriting
  `vendor/xiaomi/miuicamera-lisa` from
  `gitlab.com/NoPrincessHere/proprietary_vendor_xiaomi_miuicamera-lisa`
  (branch `seventeen`). crDroid 13 for `lisa` ships the same class of port.
- App under analysis: `com.android.camera` **5.1.001380.0** (versionCode
  510013800), extracted originally from `lisa` `OS2.0.8.0.UKOMIXM`, shipped by
  the community port as a priv-app overriding Aperture, with Android 17
  framework-compat smali patches.

**No proprietary APK or blobs are committed to this repository.** Analysis
scripts fetch the baseline locally and emit inventories/hashes only. See
[`scripts/fetch-baseline.sh`](scripts/fetch-baseline.sh).

## Contents

| Path | What |
|---|---|
| [`docs/feature-matrix.md`](docs/feature-matrix.md) | Every stock MiCam feature → mechanism → portability → strategy |
| [`docs/reverse-engineering.md`](docs/reverse-engineering.md) | Baseline provenance, APK inventory, vendor keys, session modes, A17 patches, priv-app/sepolicy |
| [`docs/eis-ois-analysis.md`](docs/eis-ois-analysis.md) | EIS/OIS deep dive: which keys/modes the stock app sets |
| [`inventory/`](inventory/) | Extracted vendor-key and session-mode inventories + APK hashes |
| [`scripts/analyze-apk.py`](scripts/analyze-apk.py) | Reproducible dex/resource string analysis |
| [`scripts/fetch-baseline.sh`](scripts/fetch-baseline.sh) | Clone the community A17 vendor baseline locally (never committed) |

## Sibling repos

- [`camera-ui`](https://github.com/micam-lisa/camera-ui) — the AOSP app
- [`camera-core`](https://github.com/micam-lisa/camera-core) — capture pipeline library
- [`eis-engine`](https://github.com/micam-lisa/eis-engine) — EIS/OIS implementation
- [`device-lisa-config`](https://github.com/micam-lisa/device-lisa-config) — `lisa` device config
- [`docs`](https://github.com/micam-lisa/docs) — org architecture + dependency map

## License

Apache-2.0. Analysis notes only; upstream MiuiCamera binary remains
Xiaomi/community-port copyright — not redistributed here.
