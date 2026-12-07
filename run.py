import argparse
from pathlib import Path
import tempfile
from core import Monitor
import json
from support import ROOT,dump,manifest

def diff(old,new):return [{'action':'gain','member':m} for m in sorted(new-old)]+[{'action':'loss','member':m} for m in sorted(old-new)]
def keys(events):return {(e['action'],e['member']) for e in events}
def run(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / 'data/snapshots.json').read_bytes())
    rows = []
    totals={m:{'true_positive':0,'false_positive':0,'false_loss':0,'missed':0} for m in ['complete_snapshot','response_union']}
    naive = {member for page in data['initial'] for member in page['members']}
    with tempfile.TemporaryDirectory() as t:
        path=Path(t)/'snapshots.db';mon=Monitor(path);mon.admit('fixture',data['initial'])
        for case in data['cases']:
            observed={m for p in case['pages'] for m in p['members']};baseline=diff(naive,observed);naive=observed
            try:result=mon.admit('fixture',case['pages'])
            except ValueError as e:result={'status':'refused','reason':str(e),'events':[]}
            expected=keys(case['expected']);row={'case':case['id'],'expected':case['expected'],'guarded':result,'baseline_events':baseline}
            for name,events in [('complete_snapshot',result['events']),('response_union',baseline)]:
                actual=keys(events);totals[name]['true_positive']+=len(actual&expected);totals[name]['false_positive']+=len(actual-expected)
                totals[name]['false_loss']+=sum(a=='loss' for a,m in actual-expected);totals[name]['missed']+=len(expected-actual)
            rows.append(row)
            # Explicit orderly reopen tests durable admission and retry state.
            mon.close();mon=Monitor(path)
        ledger=mon.ledger();final=sorted(mon.state('fixture'));mon.close()
    metrics={'snapshots_attempted':len(rows),'comparison':totals,'expected_change_events':sum(len(keys(c['expected'])) for c in data['cases']),'final_members':final,
             'scope':'Local authored pagination/restart contracts; no external API reliability estimate.'}
    dump(output/'decisions.json',rows);dump(output/'event-ledger.json',ledger);dump(output/'metrics.json',metrics)
    g,b=totals['complete_snapshot'],totals['response_union']
    report = f'''# Membership changes after incomplete reads

The fixture contains {metrics['expected_change_events']} expected changes across {len(rows)} updates. Admitting complete snapshots produced {g['true_positive']} correct events, {g['false_positive']} false events and {g['missed']} misses. Comparing the union of each response produced {b['false_positive']} false events, including {b['false_loss']} losses, and missed {b['missed']}.

The monitor requires one consistent version and an explicit end to its cursor chain. An empty complete snapshot removes the previous members. An incomplete snapshot leaves them in place. The SQLite connection is reopened between attempts. [Decisions by update](decisions.json) · [Committed changes](event-ledger.json)
'''
    (output/'report.md').write_bytes(report.encode());manifest(output);return metrics

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='results');a=p.parse_args();print(run(ROOT/a.output))
