---
name: blood-route-check
description: Check whether an agent may reuse an independently reviewed intent label before model inference. Use for a local Blood Route integration or for testing scope, freshness and review requirements.
---

# Check a routing decision before inference

Use [Blood Route v0.2.0](https://github.com/lestercrafton/blood-route/tree/v0.2.0) with its pinned Blood 0.0.21 toolchain. The result is a queue suggestion. The host still controls access and execution.

## Procedure

1. Start in a trusted project checkout. Use synthetic or redacted input. Keep the reviewed examples isolated by tenant, task and policy version. Only the host can establish whether an example is reviewed and fresh.
2. Check the pinned toolchain and build locally with network downloads disabled. If the toolchain is absent, stop before installing software.
3. Send the same request with different evidence flags. Compare the result with the expected queue for each case. An exact match with stale evidence must leave the local path.
4. Report the version and counts for each queue. Stop on malformed replies or unexpected local reuse. For an evaluation, measure wrong local answers and out-of-scope matches alongside coverage. Keep evaluation cases out of the example index.
5. Before any real use, run alongside the current workflow without modifying it. Score outcomes against independent labels and review disagreements. Even a correct label does not authorize a write.

## Local check

Run from the Blood Route repository root.

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_OFFLINE=1
blood --version
make build
./cli/blood-route --version
python3 -I - <<'PY'
import json, subprocess
from collections import Counter
base = dict(op='route', mode='exact', text='when does the office open',
            example='when does the office open', label='opening_hours',
            scope='demo:office:v1', saved_scope='demo:office:v1',
            reviewed=True, conflict=False, fresh=True, needs_human=False,
            missing=False, stalls=0)
counts = Counter()
for change, queue in [({}, 'local'), ({'fresh': False}, 'model'),
                      ({'saved_scope': 'other'}, 'model'), ({'missing': True}, 'fetch'),
                      ({'conflict': True}, 'human'), ({'needs_human': True}, 'human')]:
    run = subprocess.run(['./cli/blood-route'], input=json.dumps({**base, **change}),
                         capture_output=True, text=True, timeout=5, check=True)
    result = json.loads(run.stdout)
    if result['route'] != queue or result['label'] != (base['label'] if queue == 'local' else ''):
        raise SystemExit('unexpected route or label')
    counts[queue] += 1
print(dict(counts))
PY
```

Expect one local label, two model referrals, one request for evidence and two human reviews. No model request is made in this exercise.
