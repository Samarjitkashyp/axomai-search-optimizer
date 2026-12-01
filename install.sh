#!/usr/bin/env sh
set -eu

REPO_URL="https://github.com/Samarjitkashyp/axomai-search-optimizer.git"
TMP_DIR="$(mktemp -d)"
TARGET_BASE=".agents/skills"

if [ "${1:-}" = "--global" ]; then
  TARGET_BASE="$HOME/.gemini/config/skills"
fi

DEST_DIR="$TARGET_BASE/axomai-search-optimizer"

echo "Installing AxomAI Search Optimizer to $DEST_DIR..."
git clone --depth 1 "$REPO_URL" "$TMP_DIR" >/dev/null 2>&1

mkdir -p "$TARGET_BASE"
rm -rf "$DEST_DIR"
cp -R "$TMP_DIR/axomai-search-optimizer" "$DEST_DIR"
rm -rf "$TMP_DIR"

echo "Installed successfully at $DEST_DIR"
