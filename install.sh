#!/usr/bin/env bash
# Make the skill available in every folder, for Claude Code (~/.claude/skills) and Codex (~/.agents/skills).
# It is a link to this copy, so `git pull` updates it.   ./install.sh | ./install.sh --remove
set -euo pipefail
name=cleanyourtv-dirazur
here="$(cd "$(dirname "$0")" && pwd)/skills/$name"
case "${1:-}" in ""|--remove) ;; *) echo "usage: ./install.sh [--remove]" >&2; exit 2 ;; esac
for folder in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  link="$folder/$name"
  if [ -e "$link" ] && [ ! -L "$link" ]; then
    echo "$link is a real folder, not a link of ours; left alone." >&2; exit 1
  fi
  if [ "${1:-}" = --remove ]; then
    [ ! -L "$link" ] || rm "$link"
    echo "removed $link"
  else
    mkdir -p "$folder"
    ln -sfn "$here" "$link"
    echo "linked  $link"
  fi
done
