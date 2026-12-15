#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RULES_SRC="${SCRIPT_DIR}/global/rules"
RULES_DST="${HOME}/.gemini/config/rules"
HOOKS_SRC="${SCRIPT_DIR}/global/hooks"
HOOKS_JSON_DST="${HOME}/.gemini/config/hooks.json"
HOOKS_DST="${HOME}/.gemini/config/hooks"
LEGACY_DST="${HOME}/.gemini/rules"

mkdir -p "${RULES_DST}"

for rule in "${RULES_SRC}"/*.md; do
  [ -f "${rule}" ] || continue
  name="$(basename "${rule}")"
  ln -sf "${rule}" "${RULES_DST}/${name}"
  echo "Linked ${RULES_DST}/${name} -> ${rule}"
done

# Link global hooks configuration and scripts
for target in "${HOOKS_JSON_DST}" "${HOOKS_DST}"; do
  if [ -d "${target}" ] && [ ! -L "${target}" ]; then
    echo "ERROR: ${target} is an existing directory (not a symlink); move or remove it before running this script." >&2
    exit 1
  fi
done
ln -sfn "${HOOKS_SRC}/hooks.json" "${HOOKS_JSON_DST}"
echo "Linked ${HOOKS_JSON_DST} -> ${HOOKS_SRC}/hooks.json"
ln -sfn "${HOOKS_SRC}" "${HOOKS_DST}"
echo "Linked ${HOOKS_DST} -> ${HOOKS_SRC}"

# Prune broken symlinks in RULES_DST that point into RULES_SRC
for link in "${RULES_DST}"/*.md; do
  [ -L "${link}" ] || continue
  target="$(readlink "${link}")"
  if [[ "${target}" == "${RULES_SRC}/"* && ! -e "${link}" ]]; then
    rm -f "${link}"
    echo "Removed stale symlink ${link} -> ${target}"
  fi
done

# Clean up legacy symlinks in ~/.gemini/rules that point into RULES_SRC
if [ -d "${LEGACY_DST}" ]; then
  for link in "${LEGACY_DST}"/*.md; do
    [ -L "${link}" ] || continue
    target="$(readlink "${link}")"
    if [[ "${target}" == "${RULES_SRC}/"* ]]; then
      rm -f "${link}"
      echo "Removed legacy symlink ${link} -> ${target}"
    fi
  done
  if [ -z "$(ls -A "${LEGACY_DST}")" ]; then
    rmdir "${LEGACY_DST}"
    echo "Removed empty legacy directory ${LEGACY_DST}"
  fi
fi
