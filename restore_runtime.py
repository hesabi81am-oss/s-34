#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import os
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
BUNDLE_SHA256 = "4e958444be37a5a44227d2a1db6817ee34ea312184e06c5db0e3908aa4113192"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_member(name: str) -> PurePosixPath:
    clean = name.replace("\\", "/")
    relative = PurePosixPath(clean)
    if relative.is_absolute() or not relative.parts or any(part in {"", ".", ".."} for part in relative.parts):
        raise RuntimeError(f"unsafe runtime member: {name!r}")
    return relative


def is_symlink(info: zipfile.ZipInfo) -> bool:
    mode = (info.external_attr >> 16) & 0xFFFF
    return stat.S_ISLNK(mode)


REQUIRED_RUNTIME_FILES = (
    "main.py",
    "bot.py",
    "config.py",
    "requirements.txt",
    "VERSION",
    "data/database.json",
    "bot_runtime/__init__.py",
    "bot_runtime/shared.py",
    "core/__init__.py",
    "core/db.py",
    "core/miniapp_server.py",
    "modules/__init__.py",
    "modules/prices.py",
    "modules/portfolio.py",
    "services/__init__.py",
    "repositories/__init__.py",
    "handlers/__init__.py",
    "jobs/__init__.py",
    "ui/__init__.py",
    "scripts/docker-entrypoint.sh",
    "scripts/healthcheck.py",
    "webapp/index.html",
)


def missing_runtime_files(destination: Path) -> list[str]:
    root = destination.resolve()
    return [name for name in REQUIRED_RUNTIME_FILES if not (root / name).is_file()]


def verify_bundle(bundle: Path) -> str:
    if not bundle.is_file():
        raise FileNotFoundError(bundle)
    expected = BUNDLE_SHA256.strip().lower()
    if len(expected) != 64 or any(char not in "0123456789abcdef" for char in expected):
        raise RuntimeError("embedded runtime checksum is not finalized")
    actual = sha256(bundle)
    if actual != expected:
        raise RuntimeError(f"runtime checksum mismatch: expected {expected}, got {actual}")
    with zipfile.ZipFile(bundle) as archive:
        broken = archive.testzip()
        if broken:
            raise RuntimeError(f"runtime archive is corrupt at {broken}")
        members = {safe_member(info.filename).as_posix() for info in archive.infolist() if not info.is_dir()}
        missing_members = [name for name in REQUIRED_RUNTIME_FILES if name not in members]
        if missing_members:
            raise RuntimeError("runtime archive is incomplete; missing: " + ", ".join(missing_members))
    return actual


def ensure_runtime(destination: Path | str = ROOT, bundle: Path | str | None = None) -> dict[str, object]:
    """Restore a missing source tree from the signed runtime bundle, then verify it.

    This is intentionally idempotent: a complete source checkout is never
    overwritten, while a Railway upload containing only root bootstrap files
    can reconstruct every runtime package before compile/import checks run.
    """
    root = Path(destination).resolve()
    archive = Path(bundle).resolve() if bundle is not None else root / "sentinel_runtime.zip"
    missing_before = missing_runtime_files(root)
    restored = {"restored": 0, "skipped_existing": 0, "directories": 0}
    bundle_sha256: str | None = None
    if archive.is_file():
        bundle_sha256 = verify_bundle(archive)
    if missing_before:
        if not archive.is_file():
            raise RuntimeError(
                "runtime source tree is incomplete and sentinel_runtime.zip is unavailable; missing: "
                + ", ".join(missing_before)
            )
        restored = restore(archive, root)
    missing_after = missing_runtime_files(root)
    if missing_after:
        raise RuntimeError("runtime restoration did not produce required files: " + ", ".join(missing_after))
    return {
        **restored,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "bundle_sha256": bundle_sha256,
    }


def restore(bundle: Path, destination: Path) -> dict[str, int]:
    verify_bundle(bundle)
    destination = destination.resolve()
    restored = skipped = directories = 0
    with zipfile.ZipFile(bundle) as archive:
        for info in archive.infolist():
            relative = safe_member(info.filename)
            if is_symlink(info):
                raise RuntimeError(f"runtime symlink is forbidden: {info.filename}")
            target = (destination / Path(*relative.parts)).resolve()
            try:
                target.relative_to(destination)
            except ValueError as exc:
                raise RuntimeError(f"runtime member escapes destination: {info.filename}") from exc
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                directories += 1
                continue
            if target.exists():
                skipped += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            fd, temporary_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".restore", dir=target.parent)
            try:
                with os.fdopen(fd, "wb") as output, archive.open(info, "r") as source:
                    while chunk := source.read(1024 * 1024):
                        output.write(chunk)
                    output.flush()
                    os.fsync(output.fileno())
                mode = (info.external_attr >> 16) & 0o777
                os.chmod(temporary_name, mode or 0o644)
                os.replace(temporary_name, target)
            finally:
                try:
                    os.unlink(temporary_name)
                except FileNotFoundError:
                    pass
            restored += 1
    return {"restored": restored, "skipped_existing": skipped, "directories": directories}


def main() -> int:
    parser = argparse.ArgumentParser(description="Restore missing SENTINEL runtime files from the signed fallback bundle")
    parser.add_argument("--bundle", type=Path, default=ROOT / "sentinel_runtime.zip")
    parser.add_argument("--destination", type=Path, default=ROOT)
    parser.add_argument("--ensure", action="store_true", help="restore only when required runtime files are missing")
    args = parser.parse_args()
    result = (
        ensure_runtime(args.destination.resolve(), args.bundle.resolve())
        if args.ensure
        else restore(args.bundle.resolve(), args.destination.resolve())
    )
    print(
        "RUNTIME RESTORE OK: "
        f"restored={result['restored']} skipped_existing={result['skipped_existing']} directories={result['directories']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
