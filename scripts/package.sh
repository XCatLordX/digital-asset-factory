#!/usr/bin/env bash
# Package a product for sale: bundles only buyer-facing files into dist/<slug>-v<version>.zip
#
#   bash scripts/package.sh <slug> [version]      (version defaults to 1.0.0)
#
# Included: src/, demo-data/, README.md, .env.example
# Excluded: tests/, marketing/, .git, node_modules, __pycache__, .env, OS junk
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SLUG="${1:?usage: package.sh <slug> [version]}"
VERSION="${2:-1.0.0}"
PRODUCT="${ROOT}/products/${SLUG}"
DIST="${ROOT}/dist"
ZIP="${DIST}/${SLUG}-v${VERSION}.zip"

[[ -d "${PRODUCT}" ]] || { echo "error: ${PRODUCT} does not exist" >&2; exit 1; }
for required in src demo-data README.md .env.example; do
  [[ -e "${PRODUCT}/${required}" ]] || { echo "error: ${SLUG} is missing ${required}" >&2; exit 1; }
done

STAGE="$(mktemp -d)"
trap 'rm -rf "${STAGE}"' EXIT
mkdir -p "${STAGE}/${SLUG}"
cp -R "${PRODUCT}/src" "${PRODUCT}/demo-data" "${PRODUCT}/README.md" "${PRODUCT}/.env.example" "${STAGE}/${SLUG}/"

# Strip anything that must never ship.
find "${STAGE}" \( -name node_modules -o -name __pycache__ -o -name .git -o -name tests -o -name marketing \) -prune -exec rm -rf {} +
find "${STAGE}" \( -name '*.pyc' -o -name .DS_Store -o -name '.env' -o -name '*.log' \) -type f -delete

mkdir -p "${DIST}"
rm -f "${ZIP}"
(cd "${STAGE}" && zip -qrX "${ZIP}" "${SLUG}")

[[ -s "${ZIP}" ]] || { echo "error: ${ZIP} is empty" >&2; exit 1; }
echo "Packaged ${ZIP} ($(du -h "${ZIP}" | cut -f1), $(unzip -Z1 "${ZIP}" | grep -vc '/$') files)"
