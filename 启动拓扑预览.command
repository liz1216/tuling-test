#!/bin/zsh
cd "$(dirname "$0")"
PORT=8765
echo "Topology preview server: http://localhost:${PORT}/topology.html"
python3 -m http.server "${PORT}"
