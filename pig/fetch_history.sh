#!/usr/bin/env bash
HS=http://localhost:19888/ws/v1/history/mapreduce
echo "=== attempts of failed map task ==="
curl -s "$HS/jobs/job_1796283553351_0019/tasks/task_1796283553351_0019_m_000000/attempts" \
  | python3 -c "
import json,sys
d=json.load(sys.stdin)
atts=d.get('taskAttempts',{}).get('taskAttempt',[])
for a in atts:
    print('attempt:', a.get('id'), a.get('state'))
    print('diag:', a.get('diagnostics','')[:2000])
    print('---')
"
