#!/bin/bash
# start_production.sh
# ─────────────────────
# Pornește GamePlus în mod PRODUCȚIE cu gunicorn + eventlet (pentru SocketIO).
#
# Folosire pe server (VPS Linux):
#   chmod +x start_production.sh
#   ./start_production.sh
#
# IMPORTANT: asigură-te că în .env ai setat:
#   FLASK_CONFIG=production
#   SECRET_KEY=<o cheie reală, lungă, aleatoare>

export FLASK_CONFIG=production

# Un singur worker eventlet — OBLIGATORIU pentru WebSockets/SocketIO.
# Mai mulți workeri ar rupe conexiunile socket (fiecare worker = proces separat).
exec gunicorn \
    --worker-class eventlet \
    --workers 1 \
    --bind 0.0.0.0:${PORT:-5005} \
    --access-logfile - \
    --error-logfile - \
    --timeout 120 \
    run:app
