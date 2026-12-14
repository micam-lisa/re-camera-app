#!/usr/bin/env python3
"""String-level RE of the community MiCam (A17) APK. Stdlib only.

Usage: analyze-apk.py <MiuiCamera.apk> [--out DIR]
Emits vendor-keys.txt / session-modes.txt / apk-libs.txt / hashes.txt style
inventories into --out (default: ./inventory). Never modifies the APK.
"""
import hashlib, re, sys, zipfile
from pathlib import Path

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__); return 2
    apk = Path(sys.argv[1])
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else Path("inventory")
    out.mkdir(parents=True, exist_ok=True)
    z = zipfile.ZipFile(apk)
    strings = set()
    for name in z.namelist():
        if name.endswith(".dex"):
            for m in re.findall(rb"[\x20-\x7e]{5,160}", z.read(name)):
                strings.add(m.decode(errors="ignore"))
    vendor_keys = sorted(s for s in strings if s.startswith("com.xiaomi.") and " " not in s)
    modes = sorted({s.lstrip(" !\"#$%&'()*+,-./:;<=>?@") for s in strings
                    if "SESSION_OPERATION_MODE_" in s and " " not in s})
    eis = sorted(s for s in strings if any(k in s for k in
             ("Stabilization", "STABILIZATION", "SuperEIS", "SUPER_EIS",
              "setEnableOIS", "EIS_VALUE", "isEIS")))
    libs = sorted(n.split("/")[-1] for n in z.namelist() if n.startswith("lib/"))
    (out / "vendor-keys.txt").write_text("\n".join(vendor_keys) + "\n")
    (out / "session-modes.txt").write_text("\n".join(modes) + "\n")
    (out / "eis-strings.txt").write_text("\n".join(eis) + "\n")
    (out / "apk-libs.txt").write_text("\n".join(libs) + "\n")
    (out / "hashes.txt").write_text(f"{apk.name} sha256={sha256(apk)} size={apk.stat().st_size}\n")
    print(f"vendor-keys={len(vendor_keys)} session-modes={len(modes)} eis-strings={len(eis)} libs={len(libs)} -> {out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
