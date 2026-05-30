#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="$ROOT_DIR/build"
DIST_DIR="$ROOT_DIR/dist"
CONFIG_FILE="$ROOT_DIR/config/challenge.json"

mkdir -p "$BUILD_DIR" "$DIST_DIR"

python3 "$ROOT_DIR/tools/generate_constants.py" \
  --config "$CONFIG_FILE" \
  --all \
  --out-dir "$BUILD_DIR"

build_variant() {
  local variant="$1"
  local output_base="kode_imsak_${variant}"
  local header="generated_${variant}.h"
  local extra_flags=()

  if [[ "$variant" == "medium" ]]; then
    extra_flags+=("-no-pie")
  fi

  gcc \
    -std=c11 \
    -D_POSIX_C_SOURCE=200809L \
    -Wall -Wextra -Werror \
    -O0 -g3 \
    -fno-omit-frame-pointer \
    "${extra_flags[@]}" \
    -I"$BUILD_DIR" \
    -DKODE_IMSAK_CONFIG_HEADER=\"$header\" \
    "$ROOT_DIR/src/kode_imsak.c" \
    -o "$BUILD_DIR/${output_base}_dbg"

  gcc \
    -std=c11 \
    -D_POSIX_C_SOURCE=200809L \
    -Wall -Wextra -Werror \
    -O2 \
    -fno-stack-protector \
    -fno-omit-frame-pointer \
    -fno-plt \
    -ffunction-sections \
    -fdata-sections \
    "${extra_flags[@]}" \
    -I"$BUILD_DIR" \
    -DKODE_IMSAK_CONFIG_HEADER=\"$header\" \
    "$ROOT_DIR/src/kode_imsak.c" \
    -Wl,--gc-sections \
    -s \
    -o "$DIST_DIR/$output_base"

  sha256sum "$DIST_DIR/$output_base" > "$DIST_DIR/${output_base}.sha256"
  chmod +x "$DIST_DIR/$output_base"
  chmod +x "$BUILD_DIR/${output_base}_dbg"
}

build_variant medium
build_variant hard

printf '[+] Build complete. Binaries:\n'
ls -lh "$DIST_DIR"/kode_imsak_* | sed 's/^/    /'
