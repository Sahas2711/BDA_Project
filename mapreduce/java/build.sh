#!/usr/bin/env bash
# Compile Java MapReduce jobs against the installed Hadoop classpath.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$P4_ROOT/env.sh" > /dev/null

cd "$SCRIPT_DIR"
mkdir -p build

echo "[build] classpath size: $(hadoop classpath | wc -c) bytes"
echo "[build] javac..."
javac -cp "$(hadoop classpath)" -d build p4/MovieStats.java p4/MoviePairs.java
echo "[build] jar..."
jar cf build/movielens-mr.jar -C build .
echo "[build] OK -> $SCRIPT_DIR/build/movielens-mr.jar"
