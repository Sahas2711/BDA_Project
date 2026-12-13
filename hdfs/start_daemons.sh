#!/usr/bin/env bash
# Start single-node HDFS + YARN + JobHistory without SSH (no sshd on this box).
# Uses setsid so daemons survive the calling WSL session (Hadoop registers its
# own SIGHUP handler, which defeats plain nohup/backgrounding).
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null

start_daemon() {
    # $1 = hdfs|yarn|mapred , $2 = daemon name
    if jps 2>/dev/null | grep -qi "$3"; then
        echo "[daemon] $2 already running"
        return 0
    fi
    setsid bash -c "source '$P4_ROOT/env.sh' > /dev/null 2>&1; exec $1 --daemon start $2"
    echo "[daemon] issued start: $2"
}

status() {
    echo "--- jps ---"
    jps 2>/dev/null
    if hdfs dfsadmin -report > /dev/null 2>&1; then echo "HDFS: UP"; else echo "HDFS: DOWN"; fi
}

if [ "${1:-start}" = "stop" ]; then
    echo "[daemon] stopping..."
    mapred --daemon stop historyserver 2>/dev/null || true
    yarn --daemon stop nodemanager 2>/dev/null || true
    yarn --daemon stop resourcemanager 2>/dev/null || true
    hdfs --daemon stop datanode 2>/dev/null || true
    hdfs --daemon stop namenode 2>/dev/null || true
    sleep 3
    status
    exit 0
fi

start_daemon hdfs namenode   NameNode
sleep 3
start_daemon hdfs datanode   DataNode
sleep 3
start_daemon yarn resourcemanager ResourceManager
sleep 2
start_daemon yarn nodemanager   NodeManager
sleep 2
start_daemon mapred historyserver JobHistoryServer
sleep 3

status
echo "--- HDFS report ---"
hdfs dfsadmin -report 2>&1 | sed -n '1,14p'
