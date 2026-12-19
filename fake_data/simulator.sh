#!/bin/bash

# Qeyd: Bu fayldaki parollar yalniz lokal test muhiti ucundur ve saxta data olan bazaya aiddir. Real layihede parollar .env faylinda saxlanilir ve repoya dusmemelidir.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)" # ama bu setir nece isleyir ve ne edir bilmirem
export OLTP_DSN=postgresql://source_oltp_user:source_oltp_password@localhost:5433/source_oltp_db

"$SCRIPT_DIR/lending_dwh_venv/bin/python3" "$SCRIPT_DIR/docker_service/simulator.py"