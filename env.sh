#!/usr/bin/env bash
# Environment setup for MovieLens P4 Big Data pipeline (sourced or executed).
# - Hadoop: system Java 17, /opt/hadoop-3.4.2
# - Pig & Hive: JDK 8 from /mnt/e/bigdata-tools (extracted tarballs)
# - Perf: copies Pig/Hive runtimes to tmpfs (/tmp) because the 9p mount to
#         Windows drives is ~15x slower for jar-heavy JVM startups.

set -u

P4_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ---- Hadoop (Java 17) ----
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export HADOOP_HOME=/opt/hadoop-3.4.2
export HADOOP_CONF_DIR=/opt/hadoop-3.4.2/etc/hadoop
export PATH="$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH"

# ---- Big data tools (JDK 8 lives on E:) ----
export BIGDATA_TOOLS=/mnt/e/bigdata-tools
export JDK8_HOME="$BIGDATA_TOOLS/jdk8"
export PIG_HOME_E="$BIGDATA_TOOLS/pig-0.17.0"
export HIVE_HOME_E="$BIGDATA_TOOLS/apache-hive-3.1.3-bin"

# ---- tmpfs caching (survives until WSL restart) ----
p4_cache_runtime() {
    local name="$1" src="$2" dst="$3"
    if [ ! -d "$dst" ]; then
        echo "[env] caching $name -> $dst (one-time, ~1-2 min)..." >&2
        rm -rf "$dst.tmp"
        cp -r "$src" "$dst.tmp" && mv "$dst.tmp" "$dst" || { rm -rf "$dst.tmp"; echo "[env] WARN: cache failed for $name, using source directly" >&2; return 1; }
        echo "[env] cached $name OK" >&2
    fi
    return 0
}

# Hive: 256 jars over 9p mount => 160-240s per JVM start; tmpfs cache => ~11s.
# Pig: 11s from E: as-is (tmpfs copy costs 260s, not worth it).
p4_cache_runtime hive "$HIVE_HOME_E" /tmp/p4-hive

if [ -d /tmp/p4-hive ]; then export HIVE_HOME=/tmp/p4-hive; else export HIVE_HOME="$HIVE_HOME_E"; fi
export PIG_HOME="$PIG_HOME_E"

# ---- Hive needs Hadoop + JDK8 at runtime ----
# HIVE_HOME/jars are built against Hadoop client libs; keep HADOOP_HOME exported.
# Hive CLI must run under JDK 8 (3.1.3 is incompatible with Java 17).
p4_hive() {
    env JAVA_HOME="$JDK8_HOME" PATH="$JDK8_HOME/bin:$PATH" \
        HIVE_HOME="$HIVE_HOME" HADOOP_HOME="$HADOOP_HOME" HADOOP_CONF_DIR="$HADOOP_CONF_DIR" \
        "$HIVE_HOME/bin/hive" "$@"
}

# ---- Pig runs under JDK 8 against Hadoop/YARN ----
p4_pig() {
    env JAVA_HOME="$JDK8_HOME" PATH="$JDK8_HOME/bin:$HADOOP_HOME/bin:$PATH" \
        PIG_HOME="$PIG_HOME" HADOOP_HOME="$HADOOP_HOME" HADOOP_CONF_DIR="$HADOOP_CONF_DIR" \
        "$PIG_HOME/bin/pig" "$@"
}

export -f p4_hive p4_pig p4_cache_runtime 2>/dev/null || true

echo "[env] HADOOP_HOME=$HADOOP_HOME"
echo "[env] HIVE_HOME=$HIVE_HOME"
echo "[env] PIG_HOME=$PIG_HOME"
echo "[env] JDK8_HOME=$JDK8_HOME"
