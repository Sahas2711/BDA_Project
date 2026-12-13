#!/usr/bin/env bash
# Kill stuck app, restart NM via setsid (survives session exit), verify RUNNING.
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null 2>&1

echo "[1] kill stuck apps"
for app in $(yarn application -list 2>/dev/null | awk '/application_[0-9]+_[0-9]+/ {print $1}'); do
    echo "killing $app"
    yarn application -kill "$app" 2>&1 | tail -1 || true
done

echo "[2] stop old NM"
yarn --daemon stop nodemanager 2>&1 | tail -1 || true
sleep 3
for pid in $(jps 2>/dev/null | awk '/NodeManager/{print $1}'); do
    echo "kill leftover NM $pid"; kill -9 "$pid" 2>/dev/null || true
done
sleep 2

echo "[3] start NM via setsid"
setsid bash -c "source '$P4_ROOT/env.sh' > /dev/null 2>&1; exec yarn --daemon start nodemanager"
sleep 20

echo "[4] daemons"
jps 2>/dev/null | grep -E 'NodeManager|ResourceManager' || echo "NM missing!"

echo "[5] node state"
yarn node -list -all 2>&1 | tail -4

echo "[6] NM registered?"
grep 'Registered with ResourceManager' /opt/hadoop-3.4.2/logs/hadoop-sahas-nodemanager-Sahas.log | tail -1
