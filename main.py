#!/usr/bin/env python3
"""Salin gambar berita final ke folder output make.fun.

Program kecil ini mengambil berkas gambar yang sudah jadi
(`image.png`, satu folder dengan skrip ini) lalu menaruh
salinannya di folder output sebagai `entry.png`.

Salinan diperiksa ulang dengan hash SHA-256 supaya persis
sama byte demi byte dengan aslinya.
"""

import hashlib
import os
import sys
from pathlib import Path


SOURCE_NAME = "image.png"
TARGET_NAME = "entry.png"


def sha256_hex(data: bytes) -> str:
    """Kembalikan hash SHA-256 (hex) dari sekumpulan byte."""
    hasher = hashlib.sha256()
    hasher.update(data)
    return hasher.hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    origin = here / SOURCE_NAME

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    destination_folder = Path(output_dir)
    destination_folder.mkdir(parents=True, exist_ok=True)
    destination = destination_folder / TARGET_NAME

    payload = origin.read_bytes()
    destination.write_bytes(payload)

    copied_back = destination.read_bytes()
    if copied_back != payload:
        print("error: copied bytes differ from source", file=sys.stderr)
        return 1

    digest = sha256_hex(payload)
    if sha256_hex(copied_back) != digest:
        print("error: SHA-256 mismatch after copy", file=sys.stderr)
        return 1

    print(f"wrote {destination} ({len(payload)} bytes)")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
