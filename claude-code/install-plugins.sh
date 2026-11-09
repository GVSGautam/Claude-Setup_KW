#!/bin/sh
# Reinstall the Claude Code plugin set at user scope.
# Marketplace: anthropics/claude-plugins-official
#
# Usage: sh install-plugins.sh
set -e

echo "Adding the official marketplace..."
claude plugin marketplace add anthropics/claude-plugins-official

PLUGINS="feature-dev code-review commit-commands claude-md-management context7 \
github security-guidance frontend-design superpowers pr-review-toolkit hookify"

for p in $PLUGINS; do
  echo "Installing $p..."
  claude plugin install "$p@claude-plugins-official" --scope user || \
    echo "  ! $p failed - install it manually with /plugin"
done

echo
echo "Done. Verify inside Claude Code with:  /plugin"
echo "Then copy settings.json over ~/.claude/settings.json to set enabledPlugins."
