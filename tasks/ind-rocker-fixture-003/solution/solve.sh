#!/bin/bash
set -eu
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.txt" <<'END'
FIT 496 324 511 489 6
END
