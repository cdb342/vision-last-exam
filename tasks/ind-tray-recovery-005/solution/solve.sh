#!/bin/bash
set -eu
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.txt" <<'END'
DATUM 282 275 388 283 402 336 365 298 386 281 272 313
END
