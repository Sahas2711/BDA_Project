#!/usr/bin/env bash
# Compile the Pig UDF jar (SplitToBag).
set -eu
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$P4_ROOT/env.sh" > /dev/null

cd "$SCRIPT_DIR"
mkdir -p build

PIG_JARS="$PIG_HOME/pig-0.17.0-core-h2.jar:$PIG_HOME/lib/*:$(hadoop classpath)"
javac --release 8 -cp "$PIG_JARS" -d build SplitToBag.java
jar cf build/pig-udfs.jar -C build p4/SplitToBag.class
echo "[udf] OK -> $SCRIPT_DIR/build/pig-udfs.jar"
