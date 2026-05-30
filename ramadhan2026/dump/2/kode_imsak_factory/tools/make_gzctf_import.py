#!/usr/bin/env python3
"""Build GZCTF game import packages for Kode Imsak variants."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import pathlib
import shutil
import zipfile
from typing import Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"


VARIANT_META: Dict[str, Dict[str, object]] = {
    "medium": {
        "challenge_id": 1001,
        "challenge_title": "Kode Imsak (Medium)",
        "score": 300,
        "min_rate": 0.30,
        "difficulty": 4.8,
        "hints": [
            "Fokus ke transformasi payload 24 byte.",
            "Periksa urutan permutasi, XOR, rotate, lalu penjumlahan byte.",
            "Verifier punya jalur decoy, jangan berhenti di fungsi pertama.",
        ],
    },
    "hard": {
        "challenge_id": 1002,
        "challenge_title": "Kode Imsak (Hard)",
        "score": 450,
        "min_rate": 0.20,
        "difficulty": 7.0,
        "hints": [
            "Ada anti-analysis runtime yang mempengaruhi hasil validasi.",
            "Round transformasi lebih dari satu dan bisa ada dependency antar-byte.",
            "Bangun script inverse dari konstanta, bukan brute force.",
        ],
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--variant",
        choices=["medium", "hard", "all"],
        default="all",
        help="Variant to package",
    )
    parser.add_argument(
        "--start",
        help="Game start time in ISO8601 (default: now + 1 day, UTC)",
    )
    parser.add_argument(
        "--end",
        help="Game end time in ISO8601 (default: start + 7 days, UTC)",
    )
    return parser.parse_args()


def sha256_file(path: pathlib.Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def load_flag(variant: str) -> str:
    manifest_path = BUILD_DIR / f"manifest_{variant}.json"
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"Missing {manifest_path}. Run ./tools/build_all.sh before packaging GZCTF import."
        )

    with manifest_path.open("r", encoding="utf-8") as fh:
        manifest = json.load(fh)
    return manifest["flag"]


def iso8601_utc(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_time_window(args: argparse.Namespace) -> Tuple[str, str]:
    if args.start:
        start_dt = dt.datetime.fromisoformat(args.start.replace("Z", "+00:00"))
    else:
        start_dt = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)

    if args.end:
        end_dt = dt.datetime.fromisoformat(args.end.replace("Z", "+00:00"))
    else:
        end_dt = start_dt + dt.timedelta(days=7)

    if end_dt <= start_dt:
        raise ValueError("end time must be greater than start time")

    return iso8601_utc(start_dt), iso8601_utc(end_dt)


def build_game_payload(variant: str, challenge_id: int, start_time: str, end_time: str) -> Dict[str, object]:
    difficulty_label = variant.upper()
    return {
        "title": f"Ramadhan CTF - Kode Imsak [{difficulty_label}]",
        "summary": "Reverse challenge: bongkar verifier kode imsak dan temukan flag yang valid.",
        "content": (
            "Challenge ini berisi binary verifier jadwal imsak yang sudah stripped.\\n\\n"
            "Format flag: `RAMADHANCTF{...}`.\\n"
            "Lakukan reverse engineering untuk merekonstruksi payload valid."
        ),
        "hidden": False,
        "practiceMode": True,
        "acceptWithoutReview": True,
        "teamMemberCountLimit": 5,
        "containerCountLimit": 3,
        "startTime": start_time,
        "endTime": end_time,
        "divisions": [
            {
                "name": "Public",
                "inviteCode": None,
                "defaultPermissions": ["All"],
                "challengeConfig": [
                    {
                        "challengeId": challenge_id,
                        "permissions": ["All"],
                    }
                ],
            }
        ],
    }


def build_challenge_payload(
    variant: str,
    flag: str,
    file_hash: str,
    file_size: int,
) -> Dict[str, object]:
    meta = VARIANT_META[variant]
    return {
        "id": meta["challenge_id"],
        "title": meta["challenge_title"],
        "content": (
            "Aplikasi jadwal imsak ini terkunci.\\n\\n"
            "Tugasmu: analisis binary, pahami mekanisme validasi, lalu submit flag yang benar.\\n"
            "Binary berjalan lokal: `chmod +x kode_imsak && ./kode_imsak`"
        ),
        "category": "Reverse",
        "type": "StaticAttachment",
        "enabled": False,
        "scoring": {
            "original": meta["score"],
            "minRate": meta["min_rate"],
            "difficulty": meta["difficulty"],
        },
        "limits": {
            "submission": 0,
            "deadline": None,
        },
        "flags": {
            "disableBloodBonus": False,
            "enableTrafficCapture": False,
            "template": None,
            "static": [
                {
                    "value": flag,
                    "attachment": None,
                }
            ],
        },
        "attachment": {
            "type": "Local",
            "hash": file_hash,
            "fileName": "kode_imsak",
            "fileSize": file_size,
            "remoteUrl": None,
        },
        "hints": meta["hints"],
        "container": None,
    }


def build_manifest(
    variant: str,
    challenge_count: int,
    total_flags: int,
    total_files: int,
    total_size: int,
    game_title: str,
) -> Dict[str, object]:
    return {
        "version": "1.0",
        "format": "GZCTF-GAME",
        "exportedAt": iso8601_utc(dt.datetime.now(dt.timezone.utc)),
        "exporterVersion": "kode-imsak-factory-1.0",
        "game": {
            "id": 0,
            "title": game_title,
        },
        "statistics": {
            "challengeCount": challenge_count,
            "divisionCount": 1,
            "totalFlags": total_flags,
            "totalFiles": total_files,
            "totalFileSize": total_size,
        },
    }


def write_json(path: pathlib.Path, obj: Dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def package_variant(variant: str, start_time: str, end_time: str) -> pathlib.Path:
    binary = DIST_DIR / f"kode_imsak_{variant}"
    if not binary.exists():
        raise FileNotFoundError(f"Missing binary {binary}. Run ./tools/build_all.sh first.")

    flag = load_flag(variant)
    meta = VARIANT_META[variant]

    file_hash = sha256_file(binary)
    file_size = binary.stat().st_size

    stage = DIST_DIR / f"gzctf_import_{variant}"
    if stage.exists():
        shutil.rmtree(stage)

    (stage / "challenges").mkdir(parents=True, exist_ok=True)
    (stage / "files").mkdir(parents=True, exist_ok=True)

    challenge = build_challenge_payload(
        variant=variant,
        flag=flag,
        file_hash=file_hash,
        file_size=file_size,
    )

    game = build_game_payload(
        variant=variant,
        challenge_id=int(meta["challenge_id"]),
        start_time=start_time,
        end_time=end_time,
    )

    manifest = build_manifest(
        variant=variant,
        challenge_count=1,
        total_flags=1,
        total_files=1,
        total_size=file_size,
        game_title=str(game["title"]),
    )

    write_json(stage / "manifest.json", manifest)
    write_json(stage / "game.json", game)
    write_json(stage / "challenges" / f"challenge-{int(meta['challenge_id'])}.json", challenge)

    shutil.copy2(binary, stage / "files" / file_hash)

    out_zip = DIST_DIR / f"kode_imsak_{variant}-gzctf-import.zip"
    if out_zip.exists():
        out_zip.unlink()

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(stage).as_posix())

    return out_zip


def main() -> int:
    args = parse_args()
    start_time, end_time = parse_time_window(args)

    variants: List[str]
    if args.variant == "all":
        variants = ["medium", "hard"]
    else:
        variants = [args.variant]

    for variant in variants:
        out_zip = package_variant(variant, start_time, end_time)
        print(f"[+] Created GZCTF import package: {out_zip}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
