#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RULES_SRC="${SCRIPT_DIR}/global/rules"
RULES_DST="${HOME}/.gemini/rules"

mkdir -p "${RULES_DST}"

for rule in "${RULES_SRC}"/*.md; do
  [ -f "${rule}" ] || continue
  name="$(basename "${rule}")"
  ln -sf "${rule}" "${RULES_DST}/${name}"
  echo "Linked ${RULES_DST}/${name} -> ${rule}"
done
