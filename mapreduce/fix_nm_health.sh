#!/usr/bin/env bash
set -euo pipefail
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null

echo "[1] kill stuck app (if any)"
yarn application -kill application_1796283553351_0001 2>&1 | tail -1 || true

echo "[2] create writable YARN dirs"
mkdir -p /tmp/p4-yarn/userlogs /tmp/p4-yarn/local
chmod -R 777 /tmp/p4-yarn

echo "[3] patch yarn-site.xml with writable dirs"
YARN_SITE=/opt/hadoop-3.4.2/etc/hadoop/yarn-site.xml
if ! grep -q 'yarn.nodemanager.log-dirs' "$YARN_SITE"; then
    python3 - <<'PYEOF'
import re
path = "/opt/hadoop-3.4.2/etc/hadoop/yarn-site.xml"
with open(path) as f:
    xml = f.read()
props = """    <property>
      <name>yarn.nodemanager.log-dirs</name>
      <value>/tmp/p4-yarn/userlogs</value>
    </property>
    <property>
      <name>yarn.nodemanager.local-dirs</name>
      <value>/tmp/p4-yarn/local</value>
    </property>
"""
# insert before closing </configuration>
xml = xml.replace("</configuration>", props + "</configuration>")
with open(path, "w") as f:
    f.write(xml)
print("yarn-site.xml patched")
PYEOF
else
    echo "already patched"
fi

echo "[4] restart NodeManager"
hadoop --daemon stop nodemanager 2>&1 | tail -1 || true
sleep 3
hadoop --daemon start nodemanager 2>&1 | tail -1 || true
sleep 20

echo "[5] node state"
yarn node -list -all 2>&1 | tail -4
