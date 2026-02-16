#!/bin/bash
set -e

echo ">>> Installing dependencies..."
pip install --no-cache-dir -r requirements.txt
pip install -e .

# Provide a default configuration file if one does not already exist.
if [ ! -f /data/acme.ini ]; then
    echo ">>> No acme.ini found in /data – copying Docker default..."
    cp /app/tools/Docker/acme.ini /data/acme.ini
fi

exec "$@"
