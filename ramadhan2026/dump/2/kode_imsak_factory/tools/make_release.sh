#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST_DIR="$ROOT_DIR/dist"

"$ROOT_DIR/tools/build_all.sh"

package_variant() {
  local variant="$1"
  local binary_name="kode_imsak_${variant}"
  local stage_dir="$DIST_DIR/release_${variant}"
  local zip_name="$DIST_DIR/${binary_name}-dist.zip"

  mkdir -p "$stage_dir"

  cp -f "$DIST_DIR/$binary_name" "$stage_dir/kode_imsak"
  cp -f "$DIST_DIR/${binary_name}.sha256" "$stage_dir/SHA256SUMS"
  cp -f "$ROOT_DIR/docs/README_player_${variant}.txt" "$stage_dir/README.txt"

  (cd "$DIST_DIR" && zip -qr "$(basename "$zip_name")" "release_${variant}")

  printf '[+] Packaged %s -> %s\n' "$variant" "$zip_name"
}

package_variant medium
package_variant hard
