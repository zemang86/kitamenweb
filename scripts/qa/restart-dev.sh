#!/bin/zsh
# Turbopack dev serves a stale globals.css after edits (touching the file does not help).
# Stop whatever is on :3000, clear .next/dev, start `next dev`, wait until it answers.
cd "$(dirname "$0")/../.." || exit 1
for p in $(lsof -nP -tiTCP:3000 -sTCP:LISTEN); do kill $p; done
sleep 1
for p in $(lsof -nP -tiTCP:3000 -sTCP:LISTEN); do kill -9 $p; done
rm -rf .next/dev
nohup npm run dev -- -p 3000 > "${1:-/tmp}/kitamen-dev.log" 2>&1 &
disown
for i in {1..60}; do
  code=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/ 2>/dev/null)
  [ "$code" = "200" ] && break
  sleep 1
done
echo "dev: $code"
