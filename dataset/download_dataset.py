#!/usr/bin/env python3
"""Download and extract the full Cornell arXiv dataset from GitHub Releases."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = "keziavania/Referensi-BDL-Kelompok11"
RELEASE_TAG = "dataset-v1"
TARGET_FILENAME = "arxiv-metadata-oai-snapshot.json"
ASSETS = [
    (
        "arxiv-metadata-oai-snapshot.json.gz",
        "4a6888214b31658bfa758196701396106b24d0e7b7f1858b1705c0d043e78846",
    ),
]
EXPECTED_RAW_SHA256 = (
    "b5086d3697578b80599fd6309f3e6f863aa71be44a3748a6c16a6f16f01aed8f"
)
EXPECTED_RAW_SIZE = 5799438572
CHUNK_SIZE = 4 * 1024 * 1024
USER_AGENT = "Referensi-BDL-Kelompok11-Downloader/1.0"


def format_mib(num_bytes: int) -> str:
    """Format byte count in MiB."""
    return f"{num_bytes / (1024 * 1024):.1f} MiB"


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 digest for a file in streaming chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            buf = handle.read(CHUNK_SIZE)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def verify_sha256(path: Path, expected: str, label: str) -> None:
    """Verify a file's SHA-256 digest against the expected value."""
    print(f"Memverifikasi SHA-256 {label}...")
    actual = compute_sha256(path)
    if actual.lower() != expected.lower():
        raise ValueError(
            f"Checksum {label} tidak cocok!\n"
            f"  Diharapkan: {expected}\n"
            f"  Ditemukan : {actual}"
        )
    print(f"Checksum {label} valid ({actual[:12]}...).")


def download_asset(url: str, dest: Path) -> None:
    """Stream an asset from URL into dest via a temporary file."""
    tmp_path = dest.with_name(dest.name + ".tmp")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    print(f"Mengunduh {url} ...")

    try:
        with urllib.request.urlopen(request) as response, tmp_path.open("wb") as out:
            total_header = response.headers.get("Content-Length")
            total_bytes = int(total_header) if total_header and total_header.isdigit() else 0
            downloaded = 0
            while True:
                buf = response.read(CHUNK_SIZE)
                if not buf:
                    break
                out.write(buf)
                downloaded += len(buf)
                if total_bytes > 0:
                    pct = (downloaded / total_bytes) * 100
                    print(
                        f"\r  Progres: {format_mib(downloaded)} / {format_mib(total_bytes)} ({pct:.1f}%)",
                        end="",
                        flush=True,
                    )
                else:
                    print(f"\r  Progres: {format_mib(downloaded)}", end="", flush=True)
        print()
    except urllib.error.HTTPError as exc:
        tmp_path.unlink(missing_ok=True)
        if exc.code == 404:
            raise RuntimeError(
                f"Asset tidak ditemukan (HTTP 404): {url}\n"
                f"Kemungkinan GitHub Release '{RELEASE_TAG}' belum dipublikasikan di repositori {REPO}."
            ) from exc
        raise RuntimeError(f"Gagal mengunduh {url} (HTTP {exc.code}: {exc.reason})") from exc
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    tmp_path.replace(dest)


def extract_gzip_archive(archive_path: Path, target_path: Path, skip_verify: bool) -> None:
    """Decompress a .gz archive to target_path while verifying raw SHA-256."""
    tmp_target = target_path.with_name(target_path.name + ".tmp")
    digest = hashlib.sha256()
    written = 0
    print(f"Mengekstrak {archive_path.name} -> {target_path} ...")

    try:
        with gzip.open(archive_path, "rb") as src, tmp_target.open("wb") as dst:
            while True:
                buf = src.read(CHUNK_SIZE)
                if not buf:
                    break
                dst.write(buf)
                digest.update(buf)
                written += len(buf)
                pct = (written / EXPECTED_RAW_SIZE) * 100
                print(
                    f"\r  Ekstraksi: {format_mib(written)} / {format_mib(EXPECTED_RAW_SIZE)} ({pct:.1f}%)",
                    end="",
                    flush=True,
                )
        print()

        if not skip_verify:
            actual_hash = digest.hexdigest()
            if actual_hash.lower() != EXPECTED_RAW_SHA256.lower():
                raise ValueError(
                    f"Checksum hasil ekstraksi tidak cocok!\n"
                    f"  Diharapkan: {EXPECTED_RAW_SHA256}\n"
                    f"  Ditemukan : {actual_hash}"
                )
            print(f"Checksum hasil ekstraksi valid ({actual_hash[:12]}...).")

        tmp_target.replace(target_path)
    except Exception:
        tmp_target.unlink(missing_ok=True)
        raise


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    default_output = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description=(
            "Unduh dan ekstrak dataset penuh Cornell arXiv "
            "(arxiv-metadata-oai-snapshot.json) dari GitHub Release."
        )
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_output,
        help=f"Direktori tujuan file hasil ekstraksi (default: {default_output}).",
    )
    parser.add_argument(
        "--keep-archive",
        action="store_true",
        help="Simpan file arsip .gz setelah ekstraksi (default: hapus untuk hemat ruang).",
    )
    parser.add_argument(
        "--local-archive",
        type=Path,
        default=None,
        help="Gunakan file .gz lokal yang sudah ada tanpa mengunduh ulang dari GitHub.",
    )
    parser.add_argument(
        "--skip-verify",
        action="store_true",
        help="Lewati verifikasi checksum SHA-256.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Timpa arxiv-metadata-oai-snapshot.json jika sudah ada di output-dir.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run dataset download, verification, and extraction workflow."""
    args = parse_args(argv)
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    target_path = output_dir / TARGET_FILENAME

    if target_path.exists() and not args.force:
        size = target_path.stat().st_size
        print(
            f"File sudah ada: {target_path} ({size:,} byte / {format_mib(size)}). "
            "Gunakan --force untuk mengunduh/mengekstrak ulang."
        )
        return 0

    if args.local_archive is not None:
        archive_path = args.local_archive.resolve()
        if not archive_path.is_file():
            print(f"Error: File --local-archive tidak ditemukan: {archive_path}", file=sys.stderr)
            return 1
        try:
            if not args.skip_verify:
                verify_sha256(archive_path, ASSETS[0][1], archive_path.name)
            extract_gzip_archive(archive_path, target_path, skip_verify=args.skip_verify)
        except Exception as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        print(f"Selesai! Dataset siap digunakan di: {target_path}")
        return 0

    downloaded_paths: list[Path] = []
    try:
        for filename, expected_sha256 in ASSETS:
            asset_path = output_dir / filename
            url = f"https://github.com/{REPO}/releases/download/{RELEASE_TAG}/{filename}"
            if asset_path.exists() and not args.force:
                print(f"Menggunakan arsip yang sudah ada di {asset_path}.")
            else:
                download_asset(url, asset_path)
            if not args.skip_verify:
                verify_sha256(asset_path, expected_sha256, filename)
            downloaded_paths.append(asset_path)

        if len(downloaded_paths) == 1:
            archive_to_extract = downloaded_paths[0]
        else:
            merged_path = output_dir / f"{TARGET_FILENAME}.gz"
            with merged_path.open("wb") as merged:
                for part_path in downloaded_paths:
                    with part_path.open("rb") as part_file:
                        shutil.copyfileobj(part_file, merged, length=CHUNK_SIZE)
            archive_to_extract = merged_path

        extract_gzip_archive(archive_to_extract, target_path, skip_verify=args.skip_verify)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    finally:
        if not args.keep_archive:
            for path in downloaded_paths:
                path.unlink(missing_ok=True)
            if len(downloaded_paths) > 1:
                (output_dir / f"{TARGET_FILENAME}.gz").unlink(missing_ok=True)

    print(f"Selesai! Dataset siap digunakan di: {target_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
