#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export OLTP_HOST=localhost
export OLTP_PORT=5433
export OLTP_DB=source_oltp_db
export OLTP_USER=source_oltp_user
export OLTP_PASSWORD=source_oltp_password

"$SCRIPT_DIR/lending_dwh_venv/bin/python3" "$SCRIPT_DIR/simulator.py" "$@"