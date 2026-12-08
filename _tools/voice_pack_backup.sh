#!/usr/bin/env bash
# Back up the voice-pack asset store.  Companion to pg_backup.sh: the database
# holds pack metadata, this tree holds the audio it references; a restore of one
# without the other is incomplete.
#
# Usage:
#   _tools/voice_pack_backup.sh          (store ~/amsdp-voice-packs -> ~/amsdp/backups)
#
# Overrides (environment):
#   AMSDP_VOICE_PACK_STORE_DIR   the directory that is bind-mounted at
#                                /var/voice-packs (default: $HOME/amsdp-voice-packs)
#   AMSDP_BACKUP_DIR             where the archive is written
#                                (default: $HOME/amsdp/backups)
#
# Writes a timestamped tar.gz plus a .sha256 sidecar, verifies the archive can be
# listed before reporting success, and prints the archive name, its size and the
# number of files it contains.  Deletes nothing and rotates nothing: retention is
# a separate, unapproved policy (F-6).  Handles no secret.
set -euo pipefail

STORE="${AMSDP_VOICE_PACK_STORE_DIR:-$HOME/amsdp-voice-packs}"
DEST="${AMSDP_BACKUP_DIR:-$HOME/amsdp/backups}"
STAMP="$(date +%Y%m%d-%H%M%S)"

[[ -d "$STORE" ]] || { echo "asset store missing: $STORE" >&2; exit 1; }
mkdir -p "$DEST"

ARCHIVE="$DEST/voice_packs_${STAMP}.tar.gz"
tar czf "$ARCHIVE" -C "$(dirname "$STORE")" "$(basename "$STORE")"
tar tzf "$ARCHIVE" >/dev/null                       # integrity check
( cd "$DEST" && sha256sum "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE").sha256" )
printf '%s\n' "$(basename "$ARCHIVE")" "$(du -h "$ARCHIVE" | cut -f1)" \
  "$(tar tzf "$ARCHIVE" | grep -vc '/$' || true) file(s)"
