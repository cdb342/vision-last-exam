#!/bin/bash
set -eu
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'JSON'
{"day": "甲子", "turn": 270}
JSON
