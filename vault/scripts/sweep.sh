#!/bin/sh
# Local runner for sweep.py.
#
# Keeps sweep.py byte-identical to the copy in this repo so the two can never drift
# apart — every machine-specific value lives here, or in ~/.config/sweep/allow-emails
# (deliberately OUTSIDE the vault, so the vault never stores the address it suppresses).
#
#   ./sweep.sh            -> scan $VAULT_ROOT
#   ./sweep.sh ~/export   -> scan anything else
#
# Install the vault's copy of sweep.py as a SYMLINK to this repo, not a copy:
#   ln -s ~/ai-stack/vault/scripts/sweep.py "$VAULT_ROOT/07 Setup/scripts/sweep.py"

ALLOW=""
[ -f "$HOME/.config/sweep/allow-emails" ] && ALLOW=$(tr '\n' ',' < "$HOME/.config/sweep/allow-emails")

TARGET="${1:-$VAULT_ROOT}"
if [ -z "$TARGET" ]; then
  echo "sweep: set VAULT_ROOT or pass a path." >&2
  exit 2
fi

exec env ALLOW_EMAILS="$ALLOW" python3 "$(dirname "$0")/sweep.py" "$TARGET"
