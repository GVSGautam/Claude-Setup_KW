#!/bin/sh
# Creates a PATH shim per Hermes profile so you can type `pfmcase` instead of
# `hermes -p pfmcase`. Re-run after reinstalling Hermes (the binary path moves).
set -e
HERMES_BIN="$(command -v hermes)"
[ -n "$HERMES_BIN" ] || { echo "hermes not on PATH"; exit 1; }
mkdir -p "$HOME/.local/bin"
for p in "$@"; do
  printf '#!/bin/sh\nexec %s -p %s "$@"\n' "$HERMES_BIN" "$p" > "$HOME/.local/bin/$p"
  chmod +x "$HOME/.local/bin/$p"
  echo "created ~/.local/bin/$p"
done
echo
echo "Ensure ~/.local/bin is on PATH (add to ~/.zshrc):"
echo '  case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac'
