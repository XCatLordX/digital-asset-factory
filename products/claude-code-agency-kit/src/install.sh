#!/usr/bin/env bash
# Install a stack-specific CLAUDE.md and the agency slash commands into a client project.
#
#   bash src/install.sh --stack nextjs --target ~/clients/acme-portal --client "Acme Corp"
#   bash src/install.sh --list
#
# Existing files are never overwritten unless you pass --force.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATES_DIR="${SCRIPT_DIR}/claude-md"
COMMANDS_DIR="${SCRIPT_DIR}/commands"

STACK=""
TARGET=""
CLIENT=""
PROJECT=""
FORCE=0
DRY_RUN=0
COMMANDS_ONLY=0

usage() {
  cat <<'USAGE'
Usage: install.sh --stack STACK --target DIR [options]

Copies CLAUDE.md for STACK into DIR and the slash commands into DIR/.claude/commands/.

Required:
  --stack STACK      nextjs | fastapi | shopify   (see --list)
  --target DIR       the client project's root folder (created if missing)

Options:
  --client NAME      client name written into CLAUDE.md (default: "Internal")
  --project NAME     project name written into CLAUDE.md (default: target folder name)
  --commands-only    install only the slash commands, skip CLAUDE.md
  --force            overwrite files that already exist
  --dry-run          show what would be installed without writing anything
  --list             list available stacks and commands
  -h, --help         show this help
USAGE
}

list_assets() {
  echo "Stacks:"
  for dir in "${TEMPLATES_DIR}"/*/; do
    echo "  $(basename "${dir}")"
  done
  echo "Slash commands:"
  for file in "${COMMANDS_DIR}"/*.md; do
    echo "  /$(basename "${file}" .md)"
  done
}

die() {
  echo "error: $*" >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --stack) [[ $# -ge 2 ]] || die "--stack needs a value"; STACK="$2"; shift 2 ;;
    --target) [[ $# -ge 2 ]] || die "--target needs a value"; TARGET="$2"; shift 2 ;;
    --client) [[ $# -ge 2 ]] || die "--client needs a value"; CLIENT="$2"; shift 2 ;;
    --project) [[ $# -ge 2 ]] || die "--project needs a value"; PROJECT="$2"; shift 2 ;;
    --commands-only) COMMANDS_ONLY=1; shift ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --list) list_assets; exit 0 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; die "unknown option: $1" ;;
  esac
done

[[ "${TARGET}" == "/" ]] || TARGET="${TARGET%/}"
[[ -n "${TARGET}" ]] || { usage >&2; die "--target is required"; }
if [[ "${COMMANDS_ONLY}" -eq 0 ]]; then
  [[ -n "${STACK}" ]] || { usage >&2; die "--stack is required (or use --commands-only)"; }
  [[ -f "${TEMPLATES_DIR}/${STACK}/CLAUDE.md" ]] || die "unknown stack '${STACK}'. Run --list to see available stacks."
fi

CLIENT="${CLIENT:-Internal}"
PROJECT="${PROJECT:-$(basename "${TARGET}")}"

installed=0
skipped=0

# Escape a value for use as a sed replacement (handles / & \ and |).
sed_escape() {
  printf '%s' "$1" | sed -e 's/[\/&|\\]/\\&/g'
}

copy_file() {
  local source="$1" destination="$2" render="${3:-0}"
  if [[ -e "${destination}" && "${FORCE}" -eq 0 ]]; then
    echo "  skip     ${destination} (exists; use --force to overwrite)"
    skipped=$((skipped + 1))
    return
  fi
  if [[ "${DRY_RUN}" -eq 1 ]]; then
    echo "  would    ${destination}"
    installed=$((installed + 1))
    return
  fi
  mkdir -p "$(dirname "${destination}")"
  if [[ "${render}" -eq 1 ]]; then
    sed -e "s|{{PROJECT_NAME}}|$(sed_escape "${PROJECT}")|g" \
        -e "s|{{CLIENT_NAME}}|$(sed_escape "${CLIENT}")|g" \
        "${source}" > "${destination}"
  else
    cp "${source}" "${destination}"
  fi
  echo "  install  ${destination}"
  installed=$((installed + 1))
}

echo "Installing into ${TARGET}"
[[ "${DRY_RUN}" -eq 1 ]] || mkdir -p "${TARGET}"

if [[ "${COMMANDS_ONLY}" -eq 0 ]]; then
  copy_file "${TEMPLATES_DIR}/${STACK}/CLAUDE.md" "${TARGET}/CLAUDE.md" 1
fi
for command_file in "${COMMANDS_DIR}"/*.md; do
  copy_file "${command_file}" "${TARGET}/.claude/commands/$(basename "${command_file}")"
done

echo
if [[ "${DRY_RUN}" -eq 1 ]]; then
  echo "Dry run: ${installed} file(s) would be installed, ${skipped} skipped."
else
  echo "Done: ${installed} file(s) installed, ${skipped} skipped."
  echo "Next: cd \"${TARGET}\" && claude   then try /audit-security or /write-tests"
fi
