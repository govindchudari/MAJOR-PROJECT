"""Data Downloader & Verification Script for UniForensic v2.

This script manages dataset inventory downloads and SHA-256 integrity verification.
Raw forensic images and datasets are NOT stored in Git.
"""

import argparse
import hashlib
import sys
from pathlib import Path

DATASET_MANIFEST: dict[str, dict[str, str]] = {
    "evtx-attack-samples": {
        "url": "https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES/archive/refs/heads/master.zip",
        "sha256": "4b97d1db0401b3ae58f88abf66d40df351509fa8b1aa6a55e2d1d0c41bd58cf9",
        "output_filename": "evtx-attack-samples.zip",
        "license": "MIT",
    },
    "sqlite-forensic-corpus": {
        "url": "https://github.com/mdegrazia/SQLite-Forensic-Corpus/archive/refs/heads/main.zip",
        "sha256": "b613867c29be60ee25aa7a83d78c0e254eefd20875c7b3ddaa95b4516132ef4f",
        "output_filename": "sqlite-forensic-corpus.zip",
        "license": "Public Domain",
    },
}


def compute_sha256(filepath: Path) -> str:
    """Compute SHA-256 hash of a local file.

    Args:
        filepath: Path to target file.

    Returns:
        Hexadecimal SHA-256 checksum string.
    """
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def verify_datasets(data_dir: Path) -> bool:
    """Verify local datasets against manifest checksums.

    Args:
        data_dir: Base data directory path.

    Returns:
        True if all present datasets match checksums, False otherwise.
    """
    all_ok = True
    print(f"[*] Verifying datasets in '{data_dir}'...")

    for key, spec in DATASET_MANIFEST.items():
        target_path = data_dir / spec["output_filename"]
        if not target_path.exists():
            print(f"[-] Missing: {key} ({spec['output_filename']})")
            print(f"    Manual Download URL: {spec['url']}")
            all_ok = False
            continue

        calculated = compute_sha256(target_path)
        expected = spec["sha256"]
        if calculated == expected:
            print(f"[+] VERIFIED: {key} -> {calculated[:12]}...")
        else:
            print(f"[!] HASH MISMATCH: {key}")
            print(f"    Expected:   {expected}")
            print(f"    Calculated: {calculated}")
            all_ok = False

    return all_ok


def main() -> None:
    parser = argparse.ArgumentParser(
        description="UniForensic v2 Dataset Verification & Instructions"
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/raw"),
        help="Path to store raw datasets",
    )
    parser.add_argument(
        "--verify-all",
        action="store_true",
        help="Verify checksums of existing downloaded datasets",
    )
    args = parser.parse_args()

    args.data_dir.mkdir(parents=True, exist_ok=True)

    if args.verify_all:
        success = verify_datasets(args.data_dir)
        sys.exit(0 if success else 1)
    else:
        print("==================================================")
        print("   UniForensic v2 Dataset Download Guide          ")
        print("==================================================")
        print(f"Target Directory: {args.data_dir.resolve()}\n")
        print("Please download raw datasets manually to avoid committing large binaries:\n")
        for key, spec in DATASET_MANIFEST.items():
            print(f"[*] Dataset: {key} (License: {spec['license']})")
            print(f"    URL:    {spec['url']}")
            print(f"    File:   {args.data_dir / spec['output_filename']}")
            print(f"    SHA256: {spec['sha256']}\n")


if __name__ == "__main__":
    main()
