#!/usr/bin/env bash
# Delete finished upload package folders from Termux phone storage.
#
# After a pipeline run finishes, the downloaded pack (videos, thumbnails,
# configs) stays in ~/coderanimeme-video-* / ~/coderanimeme-experiment*
# folders so an interrupted run can resume. Once uploads are done, this
# script frees that space. The originals stay safe in Google Drive.
#
# Safety:
#   * Only folders matching coderanimeme-video-* or coderanimeme-experiment*
#     directly under $HOME are ever considered. The repo clone
#     (~/coderanimeme) and the secrets folders (~/.coderanimeme-*) are
#     never touched.
#   * A folder is deleted only if its pipeline-result.json says
#     "completed": true (upload finished). Incomplete folders are kept
#     and listed, so a half-done pack can never be deleted by accident.
#   * You confirm before anything is removed (skip with --yes).
#
# Usage:
#   bash tools/youtube/cleanup_termux.sh            # list, confirm, delete
#   bash tools/youtube/cleanup_termux.sh --yes      # delete without asking
#   bash tools/youtube/cleanup_termux.sh --force    # also delete incomplete packs
set -u

ASSUME_YES=0
FORCE=0
for arg in "$@"; do
  case "$arg" in
    --yes) ASSUME_YES=1 ;;
    --force) FORCE=1 ;;
    -h|--help)
      echo "Usage: bash tools/youtube/cleanup_termux.sh [--yes] [--force]"
      echo "Deletes completed ~/coderanimeme-video-* and ~/coderanimeme-experiment* packs."
      exit 0 ;;
    *) echo "Unknown option: $arg (try --help)" >&2; exit 2 ;;
  esac
done

is_completed() {
  # $1 = pack folder. Completed means any pipeline-result.json at the
  # folder root or one level down (long/) contains "completed": true.
  for f in "$1/pipeline-result.json" "$1"/*/pipeline-result.json; do
    [ -f "$f" ] || continue
    if grep -q '"completed": *true' "$f"; then
      return 0
    fi
  done
  return 1
}

READY=()
KEPT=()
for d in "$HOME"/coderanimeme-video-* "$HOME"/coderanimeme-experiment*; do
  [ -d "$d" ] || continue
  case "$d" in
    "$HOME"/coderanimeme-video-*|"$HOME"/coderanimeme-experiment*) ;;
    *) continue ;;
  esac
  if is_completed "$d" || [ "$FORCE" = "1" ]; then
    READY+=("$d")
  else
    KEPT+=("$d")
  fi
done

if [ "${#READY[@]}" -eq 0 ] && [ "${#KEPT[@]}" -eq 0 ]; then
  echo "No Termux upload pack folders found. Nothing to clean."
  exit 0
fi

if [ "${#READY[@]}" -gt 0 ]; then
  echo "Completed packs (upload done, safe to delete):"
  for d in "${READY[@]}"; do
    printf "  %s  (%s)\n" "$d" "$(du -sh -- "$d" 2>/dev/null | cut -f1)"
  done
else
  echo "No completed packs waiting for cleanup."
fi

if [ "${#KEPT[@]}" -gt 0 ]; then
  echo "Kept (no completed upload found — may still be needed):"
  for d in "${KEPT[@]}"; do
    printf "  %s  (%s)\n" "$d" "$(du -sh -- "$d" 2>/dev/null | cut -f1)"
  done
  if [ "$FORCE" = "0" ]; then
    echo "Tip: re-run with --force only if you are sure these uploads are done."
  fi
fi

[ "${#READY[@]}" -eq 0 ] && exit 0

if [ "$ASSUME_YES" != "1" ]; then
  printf "Delete the completed pack(s) above? [y/N] "
  read -r ans || ans=""
  case "$ans" in
    y|Y|yes|YES) ;;
    *) echo "Cancelled. Nothing deleted."; exit 0 ;;
  esac
fi

for d in "${READY[@]}"; do
  rm -rf -- "$d"
  echo "Deleted: $d"
done
echo "Cleanup done. Originals remain in Google Drive."
